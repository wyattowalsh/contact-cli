# System Overview

## Layers

```text
CLI/TUI
  -> services
    -> adapter contracts
    -> repositories
      -> SQLite store
```

## Data flow

```text
Provider/File/OS source
  -> SourceAdapter.pull_*()
  -> source_records.raw_payload_json
  -> normalization pipeline
  -> normalized source projection
  -> matching/dedupe
  -> canonical graph
  -> search index
  -> outbound mutation plan
  -> SourceAdapter.push()
```

## Boundary principle

The provider adapter boundary returns raw records and capabilities. It does not mutate the canonical graph directly.

The service layer owns sync plans, conflict detection, and canonical writes.

The repository layer owns transactions and persistence.
