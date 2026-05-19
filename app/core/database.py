"""MongoDB client lifecycle management."""

from __future__ import annotations

from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorDatabase
from pymongo.errors import PyMongoError

from app.core.config import Settings
from app.core.exceptions import DatabaseUnavailableError


class Database:
    """Own and manage a single Motor client for the application lifetime."""

    def __init__(self, settings: Settings) -> None:
        self._settings = settings
        self._client: AsyncIOMotorClient | None = None
        self._db: AsyncIOMotorDatabase | None = None

    @property
    def db(self) -> AsyncIOMotorDatabase:
        if self._db is None:
            raise DatabaseUnavailableError("Database connection has not been initialised.")
        return self._db

    async def connect(self) -> None:
        """Open the connection and verify it with a ping."""
        try:
            self._client = AsyncIOMotorClient(
                self._settings.mongodb_uri,
                tz_aware=True,
                serverSelectionTimeoutMS=5_000,
            )
            await self._client.admin.command("ping")
            self._db = self._client[self._settings.mongodb_db_name]
        except PyMongoError as exc:
            raise DatabaseUnavailableError("Cannot reach MongoDB.") from exc

    async def disconnect(self) -> None:
        """Close the client if it is open."""
        if self._client is not None:
            self._client.close()
            self._client = None
            self._db = None
