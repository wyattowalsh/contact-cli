"""Small deterministic data structures for local dedupe review."""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import StrEnum
from typing import Any


@dataclass(frozen=True, slots=True)
class ContactRecord:
    """Provider-neutral contact shape used by dedupe helpers.

    The record intentionally carries source/provenance identifiers but no provider write handles.
    Dedupe works against local snapshots and leaves destructive action to explicit review flows.
    """

    contact_id: str
    display_name: str = ""
    emails: tuple[str, ...] = ()
    phones: tuple[str, ...] = ()
    organization: str = ""
    source: str = "local"
    fields: dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True, slots=True)
class DedupeScore:
    """Deterministic score and reason trail for a possible duplicate pair."""

    left_id: str
    right_id: str
    score: float
    reasons: tuple[str, ...]


@dataclass(frozen=True, slots=True)
class CandidatePair:
    """A pair of contacts that shared at least one blocking key."""

    left_id: str
    right_id: str
    blocking_keys: tuple[str, ...]
    score: DedupeScore


class ReviewDecision(StrEnum):
    """Human-review-safe dedupe decision labels."""

    MERGE = "merge"
    KEEP_SEPARATE = "keep_separate"
    NEEDS_REVIEW = "needs_review"


@dataclass(frozen=True, slots=True)
class ReviewResolution:
    """Recorded result of a reviewer deciding what to do with a candidate pair."""

    candidate: CandidatePair
    decision: ReviewDecision
    reviewer: str
    note: str = ""


@dataclass(frozen=True, slots=True)
class FieldChange:
    """A proposed local field change with provenance for review/undo."""

    field: str
    before: Any
    after: Any
    provenance_contact_ids: tuple[str, ...]


@dataclass(frozen=True, slots=True)
class MergePreview:
    """Non-destructive merge preview for local review screens."""

    primary_id: str
    secondary_id: str
    changes: tuple[FieldChange, ...]
    conflicts: tuple[str, ...] = ()


@dataclass(frozen=True, slots=True)
class UndoMergeRecord:
    """Enough local information to reverse an accepted merge."""

    primary_before: ContactRecord
    secondary_before: ContactRecord
    preview: MergePreview
