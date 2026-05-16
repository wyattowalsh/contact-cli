# Sync Pipeline

## Pipeline stages

```text
source discovery
  -> pull remote changes
  -> persist raw records
  -> normalize records
  -> quarantine invalid records
  -> match entities
  -> apply canonical changes
  -> index search documents
  -> generate outbound plan
  -> push approved provider writes
  -> persist returned raw records
```

## Recovery boundaries

| Boundary | Checkpoint |
|---|---|
| Provider pull | sync cursor/delta token/page token |
| Raw persistence | source record hash and sync run ID |
| Normalization | normalizer version |
| Matching | match strategy version |
| Canonical application | audit event and transaction ID |
| Provider push | outbound mutation state and provider response |

## Replay modes

- Replay normalization from raw source records.
- Replay matching from normalized projections.
- Replay search index from canonical graph.
- Replay provider write plans from canonical changes, but never auto-push without review.
