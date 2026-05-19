"""FastAPI dependency providers."""

from __future__ import annotations

from typing import Annotated

import httpx
from fastapi import Depends, Request
from fastapi.security import OAuth2PasswordBearer
from motor.motor_asyncio import AsyncIOMotorDatabase

from app.core.config import Settings
from app.core.exceptions import TokenInvalidError
from app.core.security import decode_access_token
from app.models import User
from app.repositories.history import HistoryRepository
from app.repositories.protocols import IHistoryRepository, IUserRepository
from app.repositories.users import UserRepository
from app.schemas import TokenPayload
from app.services.auth import AuthService
from app.services.geolocation import GeolocationService
from app.services.lookup import LookupService

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/login")


def get_settings(request: Request) -> Settings:
    return request.app.state.settings


def get_db(request: Request) -> AsyncIOMotorDatabase:
    return request.app.state.database.db


def get_http_client(request: Request) -> httpx.AsyncClient:
    return request.app.state.http_client


def get_user_repo(db: Annotated[AsyncIOMotorDatabase, Depends(get_db)]) -> IUserRepository:
    return UserRepository(db)


def get_history_repo(db: Annotated[AsyncIOMotorDatabase, Depends(get_db)]) -> IHistoryRepository:
    return HistoryRepository(db)


def get_auth_service(
    users: Annotated[IUserRepository, Depends(get_user_repo)],
    settings: Annotated[Settings, Depends(get_settings)],
) -> AuthService:
    return AuthService(users, settings)


def get_lookup_service(
    history: Annotated[IHistoryRepository, Depends(get_history_repo)],
    client: Annotated[httpx.AsyncClient, Depends(get_http_client)],
) -> LookupService:
    return LookupService(GeolocationService(client), history)


async def get_current_user(
    token: Annotated[str, Depends(oauth2_scheme)],
    auth: Annotated[AuthService, Depends(get_auth_service)],
    settings: Annotated[Settings, Depends(get_settings)],
) -> User:
    payload = decode_access_token(token, settings)
    TokenPayload.model_validate(payload)  # raises on invalid
    return await auth.get_user(payload["sub"])