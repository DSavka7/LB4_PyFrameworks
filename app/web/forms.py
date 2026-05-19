# app/web/forms.py
from __future__ import annotations

from typing import Any

from fastapi import Request
from pydantic import BaseModel, SecretStr, ValidationError, field_validator

from app.core.exceptions import AppError
from app.web.flash import push


class RegisterForm(BaseModel):
    username: str
    password: SecretStr

    @field_validator("username")
    @classmethod
    def validate_username(cls, v: str) -> str:
        if len(v) < 3:
            raise ValueError("Username must be at least 3 characters")
        if not v.replace("_", "").replace(".", "").replace("-", "").isalnum():
            raise ValueError("Username can only contain letters, numbers, _, ., -")
        return v

    @field_validator("password")
    @classmethod
    def validate_password(cls, v: SecretStr) -> SecretStr:
        if len(v.get_secret_value()) < 8:
            raise ValueError("Password must be at least 8 characters")
        return v


class LoginForm(BaseModel):
    username: str
    password: SecretStr


async def handle_form_error(
    request: Request,
    exc: ValidationError | AppError,
    template: str,
    **context: Any,
) -> dict[str, Any]:
    """
    Handle validation or business error on form submit.
    """
    if isinstance(exc, ValidationError):
        error = exc.errors()[0]
        field = str(error["loc"][-1]).replace("_", " ").capitalize()
        message = f"{field}: {error['msg']}"
    else:
        message = exc.message

    push(request, "error", message)

    return {
        "request": request,
        "code": getattr(exc, "http_status", 400),
        **context,
    }