# Database Architect Review

## Modeling review

The schema should be normalized by default. A single mutable contact row is rejected.

## Key design choices

- Separate `people`, `names`, `contact_points`, `organizations`, and `relationships`.
- Separate `source_records` and `source_record_versions`.
- Separate `sync_cursors`, `sync_runs`, `outbox_operations`, and `outbox_attempts`.
- Use `field_provenance` and `audit_events` for lineage.
- Use FTS5 virtual table for search.

## Index review

The proposed indexes focus on:

- Provider identity lookup.
- Canonical relationship traversal.
- Dedupe candidate queues.
- Sync run history.
- Outbox state.
- Audit event time ordering.

## Migration review

Use expand-contract for breaking schema changes, especially if provider adapters or search indexing depend on the old shape.

## Open DB questions

- Whether to store raw payloads compressed after M2.
- Whether to partition source record versions after large imports.
- Whether to offer retention policies at M1 or later.
- Whether SQLCipher should be an early optional extra.
