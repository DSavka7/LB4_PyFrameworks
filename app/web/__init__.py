"""Server-rendered web frontend."""

from .deps import clear_auth_cookie, get_auth_service, optional_user, set_auth_cookie
from .flash import Flash, pop_all, push
from .forms import handle_form_error
from .router import router
from .schemas import (
    DashboardContext,
    LoginContext,
    RegisterContext,
    ResultContext,
    TemplateContext,
)

__all__ = [
    "router",
    "Flash",
    "push",
    "pop_all",
    "handle_form_error",
    "get_auth_service",
    "optional_user",
    "set_auth_cookie",
    "clear_auth_cookie",
    "DashboardContext",
    "LoginContext",
    "RegisterContext",
    "ResultContext",
    "TemplateContext",
]
