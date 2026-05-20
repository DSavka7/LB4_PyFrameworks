from __future__ import annotations

from datetime import datetime
from pydantic import BaseModel, ConfigDict


class User(BaseModel):
    """
    Domain model for application user.
    Decoupled from database and API schemas.
    """

    model_config = ConfigDict(from_attributes=True)

    id: str
    username: str
    hashed_password: str
    created_at: datetime