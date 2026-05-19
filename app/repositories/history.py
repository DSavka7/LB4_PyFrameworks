"""MongoDB-backed lookup history persistence."""

from __future__ import annotations

from datetime import UTC, datetime
from typing import Any

from motor.motor_asyncio import AsyncIOMotorDatabase
from pymongo import DESCENDING
from pymongo.errors import PyMongoError

from app.core.exceptions import DatabaseUnavailableError
from app.models import GeoLocation, LookupRecord, User
from app.repositories.base import MongoRepository


class HistoryRepository(MongoRepository):
    _COLLECTION = "lookup_history"

    def __init__(self, db: AsyncIOMotorDatabase) -> None:
        super().__init__(db, self._COLLECTION)

    async def ensure_indexes(self) -> None:
        try:
            await self._col.create_index(
                [("user_id", DESCENDING), ("queried_at", DESCENDING)]
            )
        except PyMongoError as exc:
            raise DatabaseUnavailableError() from exc

    async def save(self, user: User, location: GeoLocation) -> LookupRecord:
        doc: dict[str, Any] = {
            "user_id": user.id,
            "username": user.username,
            "ip_address": location.ip_address,
            "queried_at": datetime.now(tz=UTC),
            "location": location.model_dump(mode="json"),
        }
        try:
            result = await self._col.insert_one(doc)
        except PyMongoError as exc:
            raise DatabaseUnavailableError() from exc

        doc["_id"] = result.inserted_id
        return LookupRecord.model_validate(self._remap_id(doc))

    async def list_for_user(self, user_id: str, *, limit: int = 20) -> list[LookupRecord]:
        try:
            cursor = (
                self._col.find({"user_id": user_id})
                .sort("queried_at", DESCENDING)
                .limit(limit)
            )
            docs = await cursor.to_list(length=limit)
        except PyMongoError as exc:
            raise DatabaseUnavailableError() from exc

        return [LookupRecord.model_validate(self._remap_id(d)) for d in docs]