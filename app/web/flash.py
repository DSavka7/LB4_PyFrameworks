"""Session-backed flash messages for the server-rendered UI."""

from __future__ import annotations

from typing import Literal, TypedDict

from fastapi import Request

Category = Literal["success", "error", "info", "warning"]


class Flash(TypedDict):
    category: str
    message: str


def push(request: Request, category: Category, message: str) -> None:
    """Append a flash to the session."""
    bucket: list[Flash] = list(request.session.get("_flash", []))
    bucket.append({"category": category, "message": message})
    request.session["_flash"] = bucket


def pop_all(request: Request) -> list[Flash]:
    """Consume and return all pending flashes."""
    items = list(request.session.pop("_flash", []))
    return [{"category": str(i["category"]), "message": str(i["message"])} for i in items]
