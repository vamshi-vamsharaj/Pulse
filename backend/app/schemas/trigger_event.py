"""Response schema for trigger history."""

from __future__ import annotations

import uuid
from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict


class TriggerEventResponse(BaseModel):
    """A single historical firing of an alert."""

    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    alert_id: uuid.UUID
    price_at_trigger: Decimal
    triggered_at: datetime