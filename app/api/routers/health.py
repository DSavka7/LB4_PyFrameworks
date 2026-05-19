"""Health-check endpoint."""

from fastapi import APIRouter

router = APIRouter(prefix="/health", tags=["health"])


@router.get("", summary="Service health")
async def health() -> dict[str, str]:
    return {"status": "ok"}
