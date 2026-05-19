"""Pydantic schemas for API requests, responses, and Jinja2 template contexts."""

from __future__ import annotations

from datetime import datetime
from ipaddress import IPv4Address, IPv6Address
from typing import Any, Union

from pydantic import BaseModel, ConfigDict, SecretStr, field_validator

from app.models import LookupRecord, User


# =========================
# API REQUEST SCHEMAS
# =========================

class RegisterRequest(BaseModel):
    username: str
    password: SecretStr

    @field_validator("username")
    @classmethod
    def _validate_username(cls, v: str) -> str:
        import re
        if not (3 <= len(v) <= 50):
            raise ValueError("Username must be 3–50 characters long.")
        if not re.match(r"^[A-Za-z0-9_.\-]+$", v):
            raise ValueError("Username may only contain letters, digits, _, ., -")
        return v

    @field_validator("password")
    @classmethod
    def _validate_password(cls, v: SecretStr) -> SecretStr:
        if len(v.get_secret_value()) < 8:
            raise ValueError("Password must be at least 8 characters long.")
        return v


class LoginRequest(BaseModel):
    username: str
    password: SecretStr


class IPLookupRequest(BaseModel):
    ip: Union[IPv4Address, IPv6Address]

    @field_validator("ip", mode="before")
    @classmethod
    def _parse_ip(cls, v: Any) -> Any:
        from ipaddress import ip_address
        try:
            return ip_address(str(v))
        except ValueError:
            raise ValueError(f"'{v}' is not a valid IP address.")


# =========================
# API RESPONSE SCHEMAS
# =========================

class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    username: str
    created_at: datetime


class TokenOut(BaseModel):
    access_token: str
    token_type: str = "bearer"


class TokenPayload(BaseModel):
    sub: str


class CoordinatesOut(BaseModel):
    latitude: float
    longitude: float


class GeoLocationOut(BaseModel):
    ip_address: str
    country: str
    region: str
    city: str
    coordinates: CoordinatesOut
    timezone: str
    isp: str


class LookupRecordOut(BaseModel):
    id: str
    user_id: str
    username: str
    ip_address: str
    queried_at: datetime
    location: GeoLocationOut


# =========================
# TEMPLATE CONTEXT SCHEMAS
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