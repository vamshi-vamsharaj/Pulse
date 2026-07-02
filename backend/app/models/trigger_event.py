"""The ``trigger_events`` table — an append-only audit log of alert firings."""

from __future__ import annotations

import uuid
from datetime import datetime
from decimal import Decimal
from typing import TYPE_CHECKING

from sqlalchemy import DateTime, ForeignKey, Numeric, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, UUIDPrimaryKeyMixin

if TYPE_CHECKING:
    from app.models.alert import Alert


class TriggerEvent(UUIDPrimaryKeyMixin, Base):
    """A single firing of an alert, capturing the price that caused it."""

    __tablename__ = "trigger_events"

    alert_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("alerts.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    price_at_trigger: Mapped[Decimal] = mapped_column(Numeric(18, 8), nullable=False)
    triggered_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )

    alert: Mapped["Alert"] = relationship("Alert", back_populates="trigger_events")

    def __repr__(self) -> str:
        return f"<TriggerEvent id={self.id} alert_id={self.alert_id} price={self.price_at_trigger}>"