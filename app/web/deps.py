# app/web/deps.py
from __future__ import annotations

from typing import Annotated

from fastapi import Depends, Request, Response
from pydantic import ValidationError

from app.core.config import Settings
from app.core.exceptions import TokenInvalidError
from app.core.security import decode_access_token
from app.models import User
from app.web.schemas import TokenPayload


async def optional_user(
        request: Request,
) -> User | None:
    """Return the authenticated user from the access-token cookie, or None."""
    # Берем settings напрямую из app.state — избегаем зависимости
    settings: Settings = request.app.state.settings

    token = request.cookies.get(settings.access_token_cookie_name)
    if not token:
        return None

    try:
        # Ленивый импорт
        from app.api.deps import get_auth_service

        raw = decode_access_token(token, settings)
        tp = TokenPayload.model_validate(raw)

        auth_service = get_auth_service(...)  # FastAPI DI
        return await auth_service.get_user(tp.sub)
    except Exception:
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