"""Shared MongoDB repository base."""

from __future__ import annotations

from typing import Any

from motor.motor_asyncio import AsyncIOMotorCollection, AsyncIOMotorDatabase


class MongoRepository:

    def __init__(self, db: AsyncIOMotorDatabase, collection_name: str) -> None:
        self._col: AsyncIOMotorCollection = db[collection_name]

    @staticmethod
    def _remap_id(doc: dict[str, Any]) -> dict[str, Any]:
        out = dict(doc)
        out["id"] = str(out.pop("_id"))
        return out