"""Shared enumerations backed by native Postgres ENUM types."""

from __future__ import annotations

from enum import Enum


class UserRole(str, Enum):
    """A user's authorization level."""

    USER = "user"
    ADMIN = "admin"


class AlertCondition(str, Enum):
    """The comparison a market alert evaluates against the live price.

    Only ABOVE/BELOW are implemented: both have a well-defined evaluation
    using only the alert's own ``target_value`` and the current price. A
    percentage-change condition would additionally require persisting a
    reference price captured at alert-creation time, which is a deliberate
    scope decision deferred past this phase rather than half-implemented.
    """

    ABOVE = "ABOVE"
    BELOW = "BELOW"


class AlertStatus(str, Enum):
    """The lifecycle state of a market alert."""

    ACTIVE = "ACTIVE"
    TRIGGERED = "TRIGGERED"
    CANCELLED = "CANCELLED"