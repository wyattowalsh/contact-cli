"""Candidate generation for deterministic dedupe review."""

from __future__ import annotations

from collections import defaultdict
from itertools import combinations

from contact_cli.dedupe.blocking import blocking_keys
from contact_cli.dedupe.models import CandidatePair, ContactRecord
from contact_cli.dedupe.scoring import score_pair


def generate_candidates(
    records: list[ContactRecord], *, minimum_score: float = 0.35
) -> tuple[CandidatePair, ...]:
    """Generate stable duplicate candidates by blocking first, then scoring pairs."""
    by_id = {record.contact_id: record for record in records}
    key_to_ids: dict[str, set[str]] = defaultdict(set)
    pair_to_keys: dict[tuple[str, str], set[str]] = defaultdict(set)

    for record in records:
        for key in blocking_keys(record):
            key_to_ids[key].add(record.contact_id)

    for key in sorted(key_to_ids):
        for left_id, right_id in combinations(sorted(key_to_ids[key]), 2):
            pair_to_keys[(left_id, right_id)].add(key)

    candidates: list[CandidatePair] = []
    for left_id, right_id in sorted(pair_to_keys):
        score = score_pair(by_id[left_id], by_id[right_id])
        if score.score >= minimum_score:
            candidates.append(
                CandidatePair(
                    left_id=left_id,
                    right_id=right_id,
                    blocking_keys=tuple(sorted(pair_to_keys[(left_id, right_id)])),
                    score=score,
                )
            )

    return tuple(candidates)
