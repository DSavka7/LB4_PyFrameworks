"""Domain model → API response mappers."""

from __future__ import annotations

from app.models import GeoLocation, LookupRecord
from app.web.schemas import CoordinatesOut, GeoLocationOut, LookupRecordOut


def geo_to_out(loc: GeoLocation) -> GeoLocationOut:
    """Convert GeoLocation domain model to API output schema."""
    return GeoLocationOut(
        ip_address=loc.ip_address,
        country=loc.country,
        region=loc.region,
        city=loc.city,
        coordinates=CoordinatesOut(
            latitude=loc.latitude,
            longitude=loc.longitude,
        ),
        timezone=loc.timezone,
        isp=loc.isp,
    )


def record_to_out(rec: LookupRecord) -> LookupRecordOut:
    """Convert LookupRecord domain model to API output schema."""
    return LookupRecordOut(
        id=rec.id,
        user_id=rec.user_id,
        username=rec.username,
        ip_address=rec.ip_address,
        queried_at=rec.queried_at,
        location=geo_to_out(rec.location),
    )