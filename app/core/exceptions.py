"""Domain exceptions with associated HTTP semantics."""

from __future__ import annotations

from typing import Mapping


class AppError(Exception):
    """Base for all application-level errors."""

    http_status: int = 500
    message: str = "An unexpected error occurred."
    headers: Mapping[str, str] | None = None

    def __init__(
        self,
        message: str | None = None,
        *,
        headers: Mapping[str, str] | None = None,
    ) -> None:
        self.message = message or self.__class__.message
        self.headers = headers or self.__class__.headers
        super().__init__(self.message)


# ── Auth errors ────────────────────────────────────────────────────────────────

class UserAlreadyExistsError(AppError):
    http_status = 409
    message = "A user with that username already exists."


class InvalidCredentialsError(AppError):
    http_status = 401
    message = "Incorrect username or password."
    headers = {"WWW-Authenticate": "Bearer"}


class TokenInvalidError(AppError):
    http_status = 401
    message = "Could not validate the access token."
    headers = {"WWW-Authenticate": "Bearer"}


class UserNotFoundError(AppError):
    http_status = 404
    message = "User not found."


# ── Upstream errors ────────────────────────────────────────────────────────────

class ProviderError(AppError):
    """Geolocation provider returned an unexpected or malformed response."""
    http_status = 502
    message = "The geolocation provider returned an invalid response."


class ProviderUnavailableError(AppError):
    """Geolocation provider cannot be reached."""
    http_status = 503
    message = "The geolocation provider is currently unavailable."


# ── Infrastructure errors ──────────────────────────────────────────────────────

class DatabaseUnavailableError(AppError):
    http_status = 503
    message = "The database is currently unavailable."
