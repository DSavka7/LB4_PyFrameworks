"""Form handling utilities for server-rendered pages."""

from __future__ import annotations

from typing import Any

from fastapi import Request
from pydantic import ValidationError

from app.core.exceptions import AppError
from app.web.flash import push


def _format_validation_error(exc: ValidationError) -> str:
    """Extract readable message from Pydantic ValidationError."""
    error = exc.errors()[0]
    field = str(error["loc"][-1]).replace("_", " ").capitalize()
    return f"{field}: {error['msg']}"


async def handle_form_error(
    request: Request,
    exc: ValidationError | AppError,
    template: str,
    **context: Any,
) -> dict[str, Any]:
    """
    Handle validation or business error on form submit.

    Adds flash message and returns context for re-rendering the form.
    """
    if isinstance(exc, ValidationError):
        message = _format_validation_error(exc)
    else:
        message = exc.message

    push(request, "error", message)

    return {
        "code": getattr(exc, "http_status", 400),
        **context,
    }