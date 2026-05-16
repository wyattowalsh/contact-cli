"""Deterministic local dedupe helpers."""

from __future__ import annotations

from contact_cli.dedupe.blocking import (
    blocking_keys,
    normalize_email,
    normalize_name,
    normalize_phone,
)
from contact_cli.dedupe.candidates import generate_candidates
from contact_cli.dedupe.merge import build_merge_preview, build_undo_record
from contact_cli.dedupe.models import (
    CandidatePair,
    ContactRecord,
    DedupeScore,
    FieldChange,
    MergePreview,
    ReviewDecision,
    ReviewResolution,
    UndoMergeRecord,
)
from contact_cli.dedupe.review import recommended_decision, record_review
from contact_cli.dedupe.scoring import score_pair

__all__ = [
    "CandidatePair",
    "ContactRecord",
    "DedupeScore",
    "FieldChange",
    "MergePreview",
    "ReviewDecision",
    "ReviewResolution",
    "UndoMergeRecord",
    "blocking_keys",
    "build_merge_preview",
    "build_undo_record",
    "generate_candidates",
    "normalize_email",
    "normalize_name",
    "normalize_phone",
    "recommended_decision",
    "record_review",
    "score_pair",
]
