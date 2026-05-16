# Data Pipeline Architect Review

## Pipeline classification

Contact CLI sync is a hybrid batch and micro-batch pipeline.

## Required contracts

- Provider pull contract.
- Raw storage contract.
- Normalization contract.
- Validation and quarantine contract.
- Match and merge contract.
- Outbox publish contract.
- Provider push contract.

## Key improvements

- Cursors are committed only after durable raw storage.
- Quarantine is explicit and retryable.
- Replay is supported from raw records.
- Backfill/full resync is distinct from remote write replay.
- Lineage is preserved through field provenance and audit events.

## Remaining risks

- Provider APIs can change shape or semantics.
- Long sync runs need page-level checkpoints.
- Remote deletes require conservative tombstone logic.
