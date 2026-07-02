"""The ``alerts`` table."""

from __future__ import annotations

import uuid
from decimal import Decimal
from typing import TYPE_CHECKING

from sqlalchemy import CheckConstraint
from sqlalchemy import Enum as SAEnum
from sqlalchemy import ForeignKey, Index, Numeric, String
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, SoftDeleteMixin, TimestampMixin, UUIDPrimaryKeyMixin
from app.models.enums import AlertCondition, AlertStatus

if TYPE_CHECKING:
    from app.models.trigger_event import TriggerEvent
    from app.models.user import User


class Alert(UUIDPrimaryKeyMixin, TimestampMixin, SoftDeleteMixin, Base):
    """A user-owned market alert on a single asset symbol."""

    __tablename__ = "alerts"
    __table_args__ = (
        CheckConstraint("target_value > 0", name="ck_alerts_target_value_positive"),
        # Backs the background evaluator's "all ACTIVE alerts for BTC" query.
        Index("ix_alerts_status_asset_symbol", "status", "asset_symbol"),
    )

    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    asset_symbol: Mapped[str] = mapped_column(String(10), nullable=False, index=True)
    condition: Mapped[AlertCondition] = mapped_column(
        SAEnum(
            AlertCondition,
            name="alert_condition",
            native_enum=True,
            values_callable=lambda enum_cls: [member.value for member in enum_cls],
        ),
        nullable=False,
    )
    target_value: Mapped[Decimal] = mapped_column(Numeric(18, 8), nullable=False)
    status: Mapped[AlertStatus] = mapped_column(
        SAEnum(
            AlertStatus,
            name="alert_status",
            native_enum=True,
            values_callable=lambda enum_cls: [member.value for member in enum_cls],
        ),
        nullable=False,
        default=AlertStatus.ACTIVE,
        server_default=AlertStatus.ACTIVE.value,
        index=True,
    )

    user: Mapped["User"] = relationship("User", back_populates="alerts")
    trigger_events: Mapped[list["TriggerEvent"]] = relationship(
        "TriggerEvent",
        back_populates="alert",
        cascade="all, delete-orphan",
        order_by="TriggerEvent.triggered_at.desc()",
    )

    def __repr__(self) -> str:
        return f"<Alert id={self.id} asset={self.asset_symbol} status={self.status.value}>"