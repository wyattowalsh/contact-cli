"""Text review helpers for future TUI workflows.

This is intentionally not a Textual application yet. It provides safe presentation data for later
interactive review without adding runtime dependencies or provider-write behavior.
"""

from __future__ import annotations

from contact_cli.dedupe import CandidatePair


def candidate_summary(candidate: CandidatePair) -> str:
    """Return a deterministic one-line duplicate-review summary."""
    return (
        f"{candidate.left_id} <> {candidate.right_id} "
        f"score={candidate.score.score:.2f} reasons={','.join(candidate.score.reasons)}"
    )


__all__ = ["candidate_summary"]
