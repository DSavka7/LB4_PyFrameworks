"""MongoDB-backed user persistence."""

from __future__ import annotations

from datetime import UTC, datetime
from typing import Any

from bson import ObjectId
from bson.errors import InvalidId
from motor.motor_asyncio import AsyncIOMotorDatabase
from pymongo import ASCENDING
from pymongo.errors import DuplicateKeyError, PyMongoError

from app.core.exceptions import DatabaseUnavailableError, UserAlreadyExistsError
from app.models import User
from app.repositories.base import MongoRepository


class UserRepository(MongoRepository):
    """Repository for user CRUD operations."""

    _COLLECTION = "users"

    def __init__(self, db: AsyncIOMotorDatabase) -> None:
        super().__init__(db, self._COLLECTION)

    # ── Setup ────────────────────────────────────────────────────────────────

    async def ensure_indexes(self) -> None:
        """Create unique index on username."""
        try:
            await self._col.create_index(
                [("username", ASCENDING)], unique=True
            )
        except PyMongoError as exc:
            raise DatabaseUnavailableError() from exc

    # ── Write ────────────────────────────────────────────────────────────────

    async def create(self, username: str, hashed_password: str) -> User:
        """Create new user. Raises UserAlreadyExistsError on duplicate."""
        doc: dict[str, Any] = {
            "username": username,
            "hashed_password": hashed_password,
            "created_at": datetime.now(tz=UTC),
        }

        try:
            result = await self._col.insert_one(doc)
        except DuplicateKeyError as exc:
            raise UserAlreadyExistsError() from exc
        except PyMongoError as exc:
            raise DatabaseUnavailableError() from exc

        doc["_id"] = result.inserted_id
        return User.model_validate(self._remap_id(doc))

    # ── Read ────────────────────────────────────────────────────────────────

    async def find_by_username(self, username: str) -> User | None:
        """Find user by username."""
        try:
            doc = await self._col.find_one({"username": username})
        except PyMongoError as exc:
            raise DatabaseUnavailableError() from exc

        return User.model_validate(self._remap_id(doc)) if doc else None

    async def find_by_id(self, user_id: str) -> User | None:
        """Find user by ID."""
        try:
            oid = ObjectId(user_id)
        except InvalidId:
            return None

        try:
            doc = await self._col.find_one({"_id": oid})
        except PyMongoError as exc:
            raise DatabaseUnavailableError() from exc

        return User.model_validate(self._remap_id(doc)) if doc else None