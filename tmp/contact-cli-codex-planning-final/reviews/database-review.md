# Database Architect Review

## Result

The schema sketch is normalized to 3NF by the database-architect schema analyzer after primary keys were made explicitly `NOT NULL`.

## Changes made in this pass

- Added explicit `NOT NULL` to text primary keys in `data/schema.sql`.
- Kept raw source records separate from canonical people.
- Kept field-level provenance, audit events, dedupe candidates, conflicts, and outbound mutation outbox as first-class tables.
- Preserved SQLite FTS5 as the default search index.

## Index review

The index recommender proposed an active contact-point lookup on `(kind, normalized_value, deleted_at)`. The schema currently uses a partial index:

```sql
CREATE INDEX idx_contact_points_normalized
ON contact_points(kind, normalized_value)
WHERE deleted_at IS NULL;
```

That partial index is intentionally narrower for the hottest query pattern. If query plans show misses in practice, add a covering non-partial index during a measured migration.

## Remaining database risks

1. External-content FTS needs tests for rebuild and delete behavior.
2. JSON columns need Pydantic contract validation at repository boundaries.
3. `relationship_edges.object_id` is polymorphic, so application-level integrity checks are required.
4. Large raw payload retention needs retention settings and compaction.
5. Outbound mutation idempotency must include provider-specific remote versions.
