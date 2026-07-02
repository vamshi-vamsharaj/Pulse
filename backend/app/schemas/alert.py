"""Request/response schemas for the Alert domain."""

from __future__ import annotations

import uuid
from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.models.enums import AlertCondition, AlertStatus

# A small, deliberate allow-list rather than accepting arbitrary strings —
# prevents querying garbage symbols against CoinGecko and guarantees every
# stored alert maps to a symbol the price service actually knows how to price.
SUPPORTED_ASSET_SYMBOLS: frozenset[str] = frozenset(
    {"BTC", "ETH", "SOL", "BNB", "XRP", "ADA", "DOGE", "MATIC", "DOT", "LTC"}
)

_SORTABLE_FIELDS = frozenset({"created_at", "updated_at", "target_value", "asset_symbol"})


class AlertCreate(BaseModel):
    """Payload for ``POST /alerts``."""

    model_config = ConfigDict(extra="forbid")

    asset_symbol: str = Field(min_length=2, max_length=10)
    condition: AlertCondition
    target_value: Decimal = Field(gt=0, max_digits=18, decimal_places=8)

    @field_validator("asset_symbol")
    @classmethod
    def normalize_and_validate_symbol(cls, value: str) -> str:
        symbol = value.strip().upper()
        if symbol not in SUPPORTED_ASSET_SYMBOLS:
            supported = ", ".join(sorted(SUPPORTED_ASSET_SYMBOLS))
            raise ValueError(
                f"Unsupported asset symbol '{symbol}'. Supported symbols: {supported}."
            )
        return symbol


class AlertUpdate(BaseModel):
    """Payload for ``PATCH /alerts/{id}``. All fields optional; at least one required."""

    model_config = ConfigDict(extra="forbid")

    condition: AlertCondition | None = None
    target_value: Decimal | None = Field(
        default=None, gt=0, max_digits=18, decimal_places=8
    )


class AlertResponse(BaseModel):
    """Public-facing alert representation."""

    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    user_id: uuid.UUID
    asset_symbol: str
    condition: AlertCondition
    target_value: Decimal
    status: AlertStatus
    created_at: datetime
    updated_at: datetime


class AlertFilterParams(BaseModel):
    """Query-parameter filters accepted by ``GET /alerts`` and ``GET /admin/alerts``."""

    model_config = ConfigDict(extra="forbid")

    status: AlertStatus | None = None
    asset_symbol: str | None = None
    sort: str = Field(default="-created_at")

    @field_validator("asset_symbol")
    @classmethod
    def normalize_symbol(cls, value: str | None) -> str | None:
        return value.strip().upper() if value else value

    @field_validator("sort")
    @classmethod
    def validate_sort(cls, value: str) -> str:
        field_name = value.lstrip("-")
        if field_name not in _SORTABLE_FIELDS:
            allowed = ", ".join(sorted(_SORTABLE_FIELDS))
            raise ValueError(f"Cannot sort by '{field_name}'. Allowed fields: {allowed}.")
        return value