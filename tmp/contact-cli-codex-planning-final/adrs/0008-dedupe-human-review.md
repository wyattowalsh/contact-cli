# ADR 0008: Human review for ambiguous dedupe

Status: accepted

## Decision

Ambiguous duplicate candidates require human review.

## Rationale

Incorrect merges are highly damaging and hard to notice.

## Consequences

- Dedupe UX is product-critical.
- Candidate evidence and reject decisions must be stored.
- Auto-merge is limited to deterministic high-confidence cases.
