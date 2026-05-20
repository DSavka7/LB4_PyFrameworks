
from __future__ import annotations

from fastapi import Request, Response
from motor.motor_asyncio import AsyncIOMotorDatabase

from app.core.config import Settings
from app.core.security import decode_access_token
from app.models import User
from app.web.schemas import TokenPayload


async def optional_user(request: Request) -> User | None:

    settings: Settings = request.app.state.settings
    token = request.cookies.get(settings.access_token_cookie_name)
    if not token:
        return None

    try:
        raw = decode_access_token(token, settings)
        tp = TokenPayload.model_validate(raw)


        from app.repositories.users import UserRepository
        from app.services.auth import AuthService

        db: AsyncIOMotorDatabase = request.app.state.database.db
        users = UserRepository(db)
        auth = AuthService(users, settings)
        return await auth.get_user(tp.sub)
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