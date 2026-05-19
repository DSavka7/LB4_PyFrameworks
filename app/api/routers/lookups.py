"""Protected IP lookup and history endpoints."""

from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, BackgroundTasks, Depends, Query

from app.api.deps import get_current_user, get_lookup_service
from app.models import GeoLocation, LookupRecord, User
from app.web.schemas import CoordinatesOut, GeoLocationOut, IPLookupRequest, LookupRecordOut
from app.services.lookup import LookupService

router = APIRouter(prefix="/lookups", tags=["lookups"])


# ── Helpers ────────────────────────────────────────────────────────────────────

def _geo_out(loc: GeoLocation) -> GeoLocationOut:
    return GeoLocationOut(
        ip_address=loc.ip_address,
        country=loc.country,
        region=loc.region,
        city=loc.city,
        coordinates=CoordinatesOut(latitude=loc.latitude, longitude=loc.longitude),
        timezone=loc.timezone,
        isp=loc.isp,
    )


def _record_out(rec: LookupRecord) -> LookupRecordOut:
    return LookupRecordOut(
        id=rec.id,
        user_id=rec.user_id,
        username=rec.username,
        ip_address=rec.ip_address,
        queried_at=rec.queried_at,
        location=_geo_out(rec.location),
    )


# ── Routes ─────────────────────────────────────────────────────────────────────

@router.post("", response_model=GeoLocationOut, summary="Look up an IP address")
async def lookup_ip(
    payload: IPLookupRequest,
    tasks: BackgroundTasks,
    user: Annotated[User, Depends(get_current_user)],
    svc: Annotated[LookupService, Depends(get_lookup_service)],
) -> GeoLocationOut:
    """Fetch geolocation for *payload.ip* and persist the record in the background."""
    location = await svc.lookup(str(payload.ip))
    tasks.add_task(svc.record, user, location)
    return _geo_out(location)


@router.get(
    "/history",
    response_model=list[LookupRecordOut],
    summary="Recent lookup history for the authenticated user",
)
async def get_history(
    user: Annotated[User, Depends(get_current_user)],
    svc: Annotated[LookupService, Depends(get_lookup_service)],
    limit: Annotated[int, Query(ge=1, le=100)] = 20,
) -> list[LookupRecordOut]:
    records = await svc.history(user, limit=limit)
    return [_record_out(r) for r in records]
