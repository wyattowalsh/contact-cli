# Migration Strategy

## Tool

Use Alembic for schema migrations.

## Rules

1. Each migration does one logical operation.
2. Every migration has a downgrade or a documented irreversible reason.
3. Large updates are batched.
4. Destructive migrations require backup/export instructions.
5. Migration tests run on an empty DB and a fixture DB.
6. Schema changes that affect provider sync require a compatibility note.

## SQLite-specific caution

SQLite has limited ALTER TABLE support compared to server databases. Use Alembic batch migrations when table rebuilds are necessary.

## Expand-contract pattern

For breaking changes:

1. Expand: add new columns/tables while keeping old shape.
2. Migrate: backfill and dual-read/dual-write if needed.
3. Contract: remove old shape after validation.

## Migration metadata

Store application schema metadata:

```sql
CREATE TABLE app_metadata (
  key TEXT PRIMARY KEY,
  value TEXT NOT NULL,
  updated_at TEXT NOT NULL
);
```

Suggested keys:

- `schema_version`
- `search_index_version`
- `normalizer_version`
- `matcher_version`
- `last_successful_backup_at`

## Backup before risky migration

```bash
ct db backup --reason "pre-migration"
ct db migrate --dry-run
ct db migrate
```
