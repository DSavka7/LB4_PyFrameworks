# app/web/__init__.py
from .deps import clear_auth_cookie, optional_user, set_auth_cookie
from .flash import Flash, pop_all, push
from .forms import handle_form_error
from .schemas import (
    DashboardContext,
    LoginContext,
    RegisterContext,
    ResultContext,
    TemplateContext,
)

# router импортируем внутри main.py или factory, чтобы избежать цикла
__all__ = [
    "clear_auth_cookie",
    "optional_user",
    "set_auth_cookie",
    "Flash",
    "push",
    "pop_all",
    "handle_form_error",
    "DashboardContext",
    "LoginContext",
    "RegisterContext",
    "ResultContext",
    "TemplateContext",
]