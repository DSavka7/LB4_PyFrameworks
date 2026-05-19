"""Shared fixtures and in-memory doubles for the test suite."""

from __future__ import annotations

from collections.abc import AsyncIterator
from datetime import UTC, datetime
from typing import Any
from uuid import uuid4

import pytest
from asgi_lifespan import LifespanManager
from httpx import ASGITransport, AsyncClient

from app.api.deps import (
    get_auth_service,
    get_history_repo,
    get_lookup_service,
    get_user_repo,
)
from app.core.config import Settings
from app.core.exceptions import ProviderUnavailableError
from app.factory import create_app
from app.models import GeoLocation, LookupRecord, User
from app.services.auth import AuthService
from app.services.lookup import LookupService


# ── In-memory repository doubles ───────────────────────────────────────────────

class FakeUserRepo:
    def __init__(self) -> None:
        self._by_id: dict[str, User] = {}
        self._by_name: dict[str, User] = {}

    async def ensure_indexes(self) -> None: ...

    async def create(self, username: str, hashed_password: str) -> User:
        from app.core.exceptions import UserAlreadyExistsError
        if username in self._by_name:
            raise UserAlreadyExistsError()
        user = User(id=str(uuid4()), username=username, hashed_password=hashed_password, created_at=datetime.now(tz=UTC))
        self._by_id[user.id] = user
        self._by_name[user.username] = user
        return user

    async def find_by_username(self, username: str) -> User | None:
        return self._by_name.get(username)

    async def find_by_id(self, user_id: str) -> User | None:
        return self._by_id.get(user_id)


class FakeHistoryRepo:
    def __init__(self) -> None:
        self._records: list[LookupRecord] = []

    async def ensure_indexes(self) -> None: ...

    async def save(self, user: User, location: GeoLocation) -> LookupRecord:
        rec = LookupRecord(
            id=str(uuid4()),
            user_id=user.id,
            username=user.username,
            ip_address=location.ip_address,
            queried_at=datetime.now(tz=UTC),
            location=location,
        )
        self._records.append(rec)
        return rec

    async def list_for_user(self, user_id: str, *, limit: int = 20) -> list[LookupRecord]:
        return list(reversed([r for r in self._records if r.user_id == user_id]))[:limit]


class FakeGeoService:
    def __init__(self) -> None:
        self.fail = False

    async def lookup(self, ip: str) -> GeoLocation:
        if self.fail:
            raise ProviderUnavailableError()
        return GeoLocation(
            ip_address=ip,
            country="United States",
            region="California",
            city="Mountain View",
            latitude=37.386,
            longitude=-122.0838,
            timezone="America/Los_Angeles",
            isp="Google LLC",
            raw_payload={"source": "fake"},
        )


# ── Fixtures ───────────────────────────────────────────────────────────────────

@pytest.fixture
def bundle() -> dict[str, Any]:
    """Return the app wired with in-memory doubles, plus references to each double."""
    settings = Settings(
        JWT_SECRET_KEY="test-only-secret-key-32-chars-ok",
        MONGODB_URI="mongodb://localhost:27017",
        testing=True,
    )
    users = FakeUserRepo()
    history = FakeHistoryRepo()
    geo = FakeGeoService()

    app = create_app(settings)

    app.dependency_overrides[get_user_repo] = lambda: users
    app.dependency_overrides[get_history_repo] = lambda: history
    app.dependency_overrides[get_auth_service] = lambda: AuthService(users, settings)
    app.dependency_overrides[get_lookup_service] = lambda: LookupService(geo, history)

    return {"app": app, "settings": settings, "users": users, "history": history, "geo": geo}


@pytest.fixture
async def client(bundle: dict[str, Any]) -> AsyncIterator[AsyncClient]:
    async with LifespanManager(bundle["app"]):
        transport = ASGITransport(app=bundle["app"])
        async with AsyncClient(transport=transport, base_url="http://test") as c:
            yield c
