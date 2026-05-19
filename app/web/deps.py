"""Frontend-specific dependency resolvers and cookie helpers."""

from __future__ import annotations

from typing import Annotated

from fastapi import Depends, Request, Response
from pydantic import ValidationError

from app.api.deps import get_auth_service, get_settings
from app.core.config import Settings
from app.core.exceptions import TokenInvalidError
from app.core.security import decode_access_token
from app.models import User
from app.schemas import TokenPayload
from app.services.auth import AuthService


async def optional_user(
    request: Request,
    auth: Annotated[AuthService, Depends(get_auth_service)],
    settings: Annotated[Settings, Depends(get_settings)],
) -> User | None:
    """Return the authenticated user from the access-token cookie, or None."""
    token = request.cookies.get(settings.access_token_cookie_name)
    if not token:
        return None
    try:
        raw = decode_access_token(token, settings)
        tp = TokenPayload.model_validate(raw)
        return await auth.get_user(tp.sub)
    except (TokenInvalidError, ValidationError):
        return None


def set_auth_cookie(response: Response, token: str, settings: Settings) -> None:
    response.set_cookie(
        key=settings.access_token_cookie_name,
        value=token,
        httponly=True,
        max_age=settings.access_token_expire_minutes * 60,
        samesite="lax",
        secure=settings.is_production,
        path="/",
    )


def clear_auth_cookie(response: Response, settings: Settings) -> None:
    response.delete_cookie(
        key=settings.access_token_cookie_name,
        path="/",
        samesite="lax",
        secure=settings.is_production,
    )
