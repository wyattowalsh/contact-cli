"""Audit event data structures for local-first operations."""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass, field
from datetime import UTC, datetime
from typing import Any

from contact_cli.security.redaction import redact_mapping


@dataclass(frozen=True, slots=True)
class AuditEvent:
    """Immutable audit event suitable for local append-only storage."""

    event_type: str
    actor: str
    target_id: str
    details: Mapping[str, Any] = field(default_factory=dict)
    occurred_at: datetime = field(default_factory=lambda: datetime.now(UTC))

    def to_dict(self) -> dict[str, Any]:
        """Return a JSON-serializable, redacted event payload."""
        occurred_at = self.occurred_at
        if occurred_at.tzinfo is None:
            occurred_at = occurred_at.replace(tzinfo=UTC)
        return {
            "event_type": self.event_type,
            "actor": self.actor,
            "target_id": self.target_id,
            "details": redact_mapping(self.details),
            "occurred_at": occurred_at.astimezone(UTC).isoformat(),
        }
