from __future__ import annotations

from datetime import datetime
from pydantic import BaseModel, ConfigDict

from .geo import GeoLocation


class LookupRecord(BaseModel):
    """
    A single IP lookup history record for a user.
    """

    model_config = ConfigDict(from_attributes=True)

    id: str
    user_id: str


    username: str

    ip_address: str
    queried_at: datetime

    location: GeoLocation