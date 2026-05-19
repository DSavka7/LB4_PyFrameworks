"""Repository protocols for dependency inversion."""

from __future__ import annotations

from typing import Protocol, runtime_checkable

from app.models import GeoLocation, LookupRecord, User


@runtime_checkable
class IUserRepository(Protocol):
    async def create(self, username: str, hashed_password: str) -> User: ...
    async def find_by_username(self, username: str) -> User | None: ...
    async def find_by_id(self, user_id: str) -> User | None: ...


@runtime_checkable
class IHistoryRepository(Protocol):
    async def save(self, user: User, location: GeoLocation) -> LookupRecord: ...
    async def list_for_user(self, user_id: str, *, limit: int = 20) -> list[LookupRecord]: ...