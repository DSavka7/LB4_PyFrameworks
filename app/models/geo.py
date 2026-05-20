from __future__ import annotations

from typing import Any
from pydantic import BaseModel, ConfigDict, Field


class GeoLocation(BaseModel):
    """
    Normalised geolocation data returned by external provider (ipwho.is).
    """

    model_config = ConfigDict(from_attributes=True)

    ip_address: str
    country: str
    region: str
    city: str
    latitude: float
    longitude: float
    timezone: str
    isp: str

    raw_payload: dict[str, Any] = Field(
        default_factory=dict,
        description="Raw response from ipwho.is API for debugging and traceability"
    )