"""Review decision helpers for duplicate candidates."""

from __future__ import annotations

from contact_cli.dedupe.models import CandidatePair, ReviewDecision, ReviewResolution


def recommended_decision(candidate: CandidatePair) -> ReviewDecision:
    """Return an explainable recommendation; callers must still record explicit review."""
    reasons = set(candidate.score.reasons)
    if candidate.score.score >= 0.9 and {"exact_email", "exact_phone"} & reasons:
        return ReviewDecision.MERGE
    if candidate.score.score < 0.5:
        return ReviewDecision.KEEP_SEPARATE
    return ReviewDecision.NEEDS_REVIEW


def record_review(
    candidate: CandidatePair, decision: ReviewDecision, reviewer: str, note: str = ""
) -> ReviewResolution:
    """Create an immutable review result for audit storage by a caller."""
    if not reviewer.strip():
        msg = "reviewer is required for dedupe review decisions"
        raise ValueError(msg)
    return ReviewResolution(candidate=candidate, decision=decision, reviewer=reviewer, note=note)
