"""Server-rendered Jinja2 pages with clean separation of concerns."""

from __future__ import annotations

from pathlib import Path
from typing import Annotated, Any

from fastapi import APIRouter, Depends, Form, Request, status
from fastapi.responses import HTMLResponse, RedirectResponse, Response
from fastapi.templating import Jinja2Templates
from pydantic import ValidationError

from app.api.deps import get_lookup_service, get_settings
from app.core.config import Settings
from app.core.exceptions import AppError
from app.models import User
from app.schemas import IPLookupRequest, LoginRequest, RegisterRequest
from app.services.auth import AuthService
from app.services.lookup import LookupService
from app.web.deps import (
    clear_auth_cookie,
    get_auth_service,
    optional_user,
    set_auth_cookie,
)
from app.web.flash import Flash, pop_all, push
from app.web.forms import handle_form_error

router = APIRouter(include_in_schema=False)

# ── Template Setup ─────────────────────────────────────────────────────────────
templates = Jinja2Templates(
    directory=str(Path(__file__).resolve().parent.parent / "web" / "templates")
)

# ── Dependency Type Aliases ────────────────────────────────────────────────────
_OUser = Annotated[User | None, Depends(optional_user)]
_Settings = Annotated[Settings, Depends(get_settings)]
_Auth = Annotated[AuthService, Depends(get_auth_service)]
_Lookup = Annotated[LookupService, Depends(get_lookup_service)]


# ── Helper Functions ───────────────────────────────────────────────────────────

def _redirect(path: str) -> RedirectResponse:
    """Return 303 See Other redirect (proper for POST → GET)."""
    return RedirectResponse(url=path, status_code=status.HTTP_303_SEE_OTHER)


def _render(
    request: Request,
    template_name: str,
    *,
    status_code: int = 200,
    **context: Any,
) -> HTMLResponse:
    """Render template with automatic flash message handling."""
    flashes = pop_all(request)
    return templates.TemplateResponse(
        request=request,
        name=template_name,
        context={"request": request, "flashes": flashes, **context},
        status_code=status_code,
    )


# ── Routes ─────────────────────────────────────────────────────────────────────

@router.get("/", response_class=HTMLResponse, name="home")
async def home(
    request: Request,
    user: _OUser,
    lookup_service: _Lookup,
    settings: _Settings,
) -> Response:
    """Main dashboard page — requires authentication."""
    if not user:
        push(request, "info", "Please log in to access the dashboard.")
        return _redirect("/login")

    history = await lookup_service.history(
        user, limit=settings.history_page_limit
    )

    return _render(
        request,
        "pages/dashboard.html",
        user=user,
        history=history,
        ip_value="",
    )


@router.get("/login", response_class=HTMLResponse)
async def login_page(request: Request, user: _OUser) -> Response:
    if user:
        return _redirect("/")
    return _render(request, "pages/login.html", username_value="")


@router.post("/login", response_class=HTMLResponse)
async def login_submit(
    request: Request,
    username: Annotated[str, Form()],
    password: Annotated[str, Form()],
    auth_service: _Auth,
    user: _OUser,
) -> Response:
    if user:
        return _redirect("/")

    try:
        token = await auth_service.authenticate(
            LoginRequest(username=username, password=password)
        )
    except (ValidationError, AppError) as exc:
        context = await handle_form_error(
            request, exc, "pages/login.html", username_value=username
        )
        return _render(request, "pages/login.html", **context)

    push(request, "success", f"Welcome back, {username}!")
    response = _redirect("/")
    set_auth_cookie(response, token, request.app.state.settings)
    return response


@router.get("/register", response_class=HTMLResponse)
async def register_page(request: Request, user: _OUser) -> Response:
    if user:
        return _redirect("/")
    return _render(request, "pages/register.html", username_value="")


@router.post("/register", response_class=HTMLResponse)
async def register_submit(
    request: Request,
    username: Annotated[str, Form()],
    password: Annotated[str, Form()],
    auth_service: _Auth,
    user: _OUser,
) -> Response:
    if user:
        return _redirect("/")

    try:
        await auth_service.register(
            RegisterRequest(username=username, password=password)
        )
    except (ValidationError, AppError) as exc:
        context = await handle_form_error(
            request, exc, "pages/register.html", username_value=username
        )
        return _render(request, "pages/register.html", **context)

    push(request, "success", "Account created! You can now log in.")
    return _redirect("/login")


@router.post("/logout")
async def logout(request: Request, settings: _Settings) -> Response:
    request.session.pop("last_result", None)
    push(request, "info", "You have been signed out.")

    response = _redirect("/login")
    clear_auth_cookie(response, settings)
    return response


@router.post("/lookup", response_class=HTMLResponse)
async def lookup_submit(
    request: Request,
    ip_address: Annotated[str, Form()],
    user: _OUser,
    lookup_service: _Lookup,
    settings: _Settings,
) -> Response:
    if not user:
        push(request, "info", "Please log in to perform a lookup.")
        return _redirect("/login")

    history = await lookup_service.history(
        user, limit=settings.history_page_limit
    )

    try:
        validated = IPLookupRequest(ip=ip_address)
        location = await lookup_service.lookup(str(validated.ip))
        await lookup_service.record(user, location)
    except (ValidationError, AppError) as exc:
        context = await handle_form_error(
            request,
            exc,
            "pages/dashboard.html",
            user=user,
            history=history,
            ip_value=ip_address,
        )
        return _render(request, "pages/dashboard.html", **context)

    # Save result for /result page
    request.session["last_result"] = location.model_dump(mode="json")
    push(request, "success", f"Geolocation loaded for {location.ip_address}.")
    return _redirect("/result")


@router.get("/result", response_class=HTMLResponse)
async def result_page(request: Request, user: _OUser) -> Response:
    if not user:
        push(request, "info", "Please log in to view results.")
        return _redirect("/login")

    result = request.session.get("last_result")
    if not result:
        push(request, "info", "Run a lookup first to see results here.")
        return _redirect("/")

    return _render(request, "pages/result.html", user=user, result=result)