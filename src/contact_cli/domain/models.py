"""Typed domain objects for local contact storage and operation results."""

from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum


class OperationStatus(StrEnum):
    """Result status for safe local operations."""

    PLANNED = "planned"
    APPLIED = "applied"
    SKIPPED = "skipped"
    BLOCKED = "blocked"


@dataclass(frozen=True, slots=True)
class OperationResult:
    """Machine-readable result for CLI/service operations."""

    status: OperationStatus
    message: str
    affected: int = 0


@dataclass(frozen=True, slots=True)
class SourceAccount:
    """A local or provider-backed source namespace."""

    id: int
    provider: str
    account_uid: str
    display_name: str | None = None


@dataclass(frozen=True, slots=True)
class RawRecord:
    """An immutable source payload captured before normalization."""

    id: int
    source_account_id: int
    source_record_id: str | None
    format: str
    payload: str
    content_hash: str
    quarantine_reason: str | None = None


@dataclass(frozen=True, slots=True)
class Contact:
    """Canonical contact fields supported by the initial local store."""

    id: int
    display_name: str
    given_name: str | None = None
    family_name: str | None = None
    email: str | None = None
    phone: str | None = None
    organization: str | None = None
    notes: str | None = None
    provenance_raw_record_id: int | None = None


@dataclass(frozen=True, slots=True)
class QuarantineRecord:
    """A malformed import row retained as raw data with an explanation."""

    raw_record_id: int
    reason: str
    payload: str


@dataclass(frozen=True, slots=True)
class ImportResult:
    """Summary returned by file importers."""

    imported: int
    quarantined: int
    raw_record_ids: tuple[int, ...]
    contact_ids: tuple[int, ...]
    quarantine: tuple[QuarantineRecord, ...]
