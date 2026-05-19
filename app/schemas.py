"""Typed context schemas for Jinja2 templates."""

from __future__ import annotations

from typing import Any

from pydantic import BaseModel, ConfigDict

from app.models import LookupRecord, User


# =========================
# API SCHEMAS
# =========================

class RegisterRequest(BaseModel):
    username: str
    password: str


class LoginRequest(BaseModel):
    username: str
    password: str


class TokenPayload(BaseModel):
    sub: str


# =========================
# TEMPLATE SCHEMAS
# =========================

class FlashMessage(BaseModel):
    category: str
    message: str


class BaseTemplateContext(BaseModel):
    """Base context available in all templates."""
    model_config = ConfigDict(arbitrary_types_allowed=True)

    request: Any
    user: User | None = None
    flashes: list[FlashMessage] = []


class DashboardContext(BaseTemplateContext):
    history: list[LookupRecord]
    ip_value: str = ""


class LoginContext(BaseTemplateContext):
    username_value: str = ""


class RegisterContext(BaseTemplateContext):
    username_value: str = ""


class ResultContext(BaseTemplateContext):
    result: dict[str, Any] | None = None


TemplateContext = (
    DashboardContext
    | LoginContext
    | RegisterContext
    | ResultContext
)