"""Authentication business logic."""

from __future__ import annotations

from app.core.config import Settings
from app.core.exceptions import InvalidCredentialsError, TokenInvalidError, UserAlreadyExistsError
from app.core.security import create_access_token, hash_password, verify_password
from app.models import User
from app.repositories.protocols import IUserRepository
from app.web.schemas import LoginRequest, RegisterRequest


class AuthService:
    """Handles user registration and login."""

    def __init__(self, users: IUserRepository, settings: Settings) -> None:
        self._users = users
        self._settings = settings

    async def register(self, payload: RegisterRequest) -> User:
        if await self._users.find_by_username(payload.username):
            raise UserAlreadyExistsError()

        return await self._users.create(
            username=payload.username,
            hashed_password=hash_password(payload.password.get_secret_value()),
        )

    async def authenticate(self, payload: LoginRequest) -> str:
        user = await self._users.find_by_username(payload.username)
        if not user or not verify_password(payload.password.get_secret_value(), user.hashed_password):
            raise InvalidCredentialsError()

        return create_access_token(user.id, self._settings)

    async def get_user(self, user_id: str) -> User:
        user = await self._users.find_by_id(user_id)
        if not user:
            raise TokenInvalidError()
        return user