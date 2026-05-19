"""Internal domain models — decoupled from both the DB schema and API contracts."""

from __future__ import annotations

from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict, Field


class User(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    username: str
    hashed_password: str
    created_at: datetime


class GeoLocation(BaseModel):
    """Normalised geolocation data returned by the upstream provider."""

    model_config = ConfigDict(from_attributes=True)

    ip_address: str
    country: str
    region: str
    city: str
    latitude: float
    longitude: float
    timezone: str
    isp: str
    raw_payload: dict[str, Any] = Field(default_factory=dict)


class LookupRecord(BaseModel):
    """A single entry in a user's lookup history."""

    model_config = ConfigDict(from_attributes=True)

    id: str
    user_id: str
    username: str
    ip_address: str
    queried_at: datetime
    location: GeoLocation
