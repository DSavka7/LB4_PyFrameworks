"""Protected IP lookup and history endpoints."""

from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, BackgroundTasks, Depends, Query


from app.mappers import geo_to_out, record_to_out
from app.models import User
from app.schemas import GeoLocationOut, IPLookupRequest, LookupRecordOut
from app.services.lookup import LookupService

router = APIRouter(prefix="/lookups", tags=["lookups"])


@router.post(
    "",
    response_model=GeoLocationOut,
    summary="Look up an IP address"
)
async def lookup_ip(
    payload: IPLookupRequest,
    tasks: BackgroundTasks,
    user: Annotated[User, Depends(get_current_user)],
    svc: Annotated[LookupService, Depends(get_lookup_service)],
) -> GeoLocationOut:
    """Perform IP geolocation lookup and save to history."""
    location = await svc.lookup(str(payload.ip))
    tasks.add_task(svc.record, user, location)
    return geo_to_out(location)


@router.get(
    "/history",
    response_model=list[LookupRecordOut],
    summary="Get recent lookup history"
)
async def get_history(
    user: Annotated[User, Depends(get_current_user)],
    svc: Annotated[LookupService, Depends(get_lookup_service)],
    limit: Annotated[int, Query(ge=1, le=100)] = 20,
) -> list[LookupRecordOut]:
    """Return user's lookup history."""
    records = await svc.history(user, limit=limit)
    return [record_to_out(r) for r in records]