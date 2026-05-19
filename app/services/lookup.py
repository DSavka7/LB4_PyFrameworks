"""Lookup business logic service."""

from __future__ import annotations

from app.models import GeoLocation, LookupRecord, User
from app.repositories.protocols import IHistoryRepository
from app.services.geolocation import GeolocationService


class LookupService:
    """Orchestrates IP geolocation and history persistence."""

    def __init__(self, geo: GeolocationService, history: IHistoryRepository) -> None:
        self._geo = geo
        self._history = history

    async def lookup(self, ip: str) -> GeoLocation:
        """Fetch geolocation data for *ip* from the upstream provider."""
        return await self._geo.lookup(ip)

    async def record(self, user: User, location: GeoLocation) -> LookupRecord:
        """Persist a lookup record for *user*."""
        return await self._history.save(user, location)

    async def history(self, user: User, *, limit: int = 20) -> list[LookupRecord]:
        """Return recent lookup records for *user*."""
        return await self._history.list_for_user(user.id, limit=limit)