# app/web/router.py
from fastapi import APIRouter, Depends, Form, Request, Response
from fastapi.templating import Jinja2Templates

from app.core.exceptions import AppError
from app.web.deps import clear_auth_cookie, optional_user, set_auth_cookie
from app.web.flash import push
from app.web.forms import LoginForm, RegisterForm

router = APIRouter()

# Максимально безопасная настройка Jinja2
templates = Jinja2Templates(directory="app/web/templates")
templates.env.cache = None
templates.env.auto_reload = True


@router.get("/")
async def dashboard(request: Request, user=Depends(optional_user)):
    if not user:
        return templates.TemplateResponse(
            template_name="auth/login.html",   # явно указываем имя параметра
            context={"request": request, "username_value": ""}
        )

    return templates.TemplateResponse(
        template_name="dashboard.html",
        context={
            "request": request,
            "user": user,
            "history": [],
            "ip_value": ""
        }
    )


@router.get("/login")
async def login_page(request: Request):
    return templates.TemplateResponse(
        template_name="auth/login.html",
        context={"request": request, "username_value": ""}
    )


@router.post("/login")
async def login_post(
    request: Request,
    response: Response,
    username: str = Form(...),
    password: str = Form(...),
):
    from app.api.deps import get_auth_service

    try:
        form = LoginForm(username=username, password=password)
        auth_service = get_auth_service(...)
        token = await auth_service.authenticate(form)

        set_auth_cookie(response, token, request.app.state.settings)
        push(request, "success", "Successfully logged in")
        return response
    except AppError:
        return templates.TemplateResponse(
            template_name="auth/login.html",
            context={"request": request, "username_value": username}
        )


@router.get("/register")
async def register_page(request: Request):
    return templates.TemplateResponse(
        template_name="auth/register.html",
        context={"request": request, "username_value": ""}
    )


@router.post("/register")
async def register_post(
    request: Request,
    response: Response,
    username: str = Form(...),
    password: str = Form(...),
):
    from app.api.deps import get_auth_service

    try:
        form = RegisterForm(username=username, password=password)
        auth_service = get_auth_service(...)
        await auth_service.register(form)

        push(request, "success", "Account created successfully")
        return response
    except AppError:
        return templates.TemplateResponse(
            template_name="auth/register.html",
            context={"request": request, "username_value": username}
        )


@router.post("/logout")
async def logout(response: Response):
    clear_auth_cookie(response, response.request.app.state.settings)
    return {"message": "Logged out"}