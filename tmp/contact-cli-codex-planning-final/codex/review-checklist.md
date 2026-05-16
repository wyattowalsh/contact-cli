# Review Checklist

Applied skill: `honest-review`.

## Always check

- Does the change match the active task scope?
- Does it violate browser cookie policy?
- Does it preserve raw provider records before normalization?
- Does it use provider adapter contracts instead of direct provider calls from CLI?
- Does every risky operation have dry-run or confirmation?
- Does it avoid logging secrets or PII?
- Does it use `uv`, Ruff, ty, and pytest commands?
- Does it add dependencies only with dependency-radar updates?

## Provider-specific checks

- Google writes include etag and are sequential.
- Microsoft delta stores full deltaLink.
- CardDAV writes use If-Match.
- Expired cursors trigger full resync, not data deletion.

## Database checks

- Foreign keys exist.
- Uniqueness constraints match identity semantics.
- Migrations are reversible or documented.
- Indexes are justified by query paths.
- Raw record history is not accidentally overwritten.

## Dedupe checks

- Ambiguous merges are not automatic.
- Candidate evidence is stored.
- Reject decisions suppress repeats.
- Merge undo is tested.

## Reporting format

```text
Strengths
- ...

Findings
1. [P1/S1 confidence 0.90] Title
   Evidence: file:line
   Why it matters:
   Fix:

Validation
- command: pass/fail/not run
```
