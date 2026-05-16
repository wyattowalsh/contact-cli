# Sync State

## sync_runs

```sql
CREATE TABLE sync_runs (
  id TEXT PRIMARY KEY,
  source_account_id TEXT REFERENCES source_accounts(id),
  address_book_id TEXT REFERENCES address_books(id),
  mode TEXT NOT NULL,
  status TEXT NOT NULL,
  started_at TEXT NOT NULL,
  finished_at TEXT,
  error_class TEXT,
  error_message TEXT,
  stats_json TEXT NOT NULL DEFAULT '{}'
);
```

## sync_cursors

```sql
CREATE TABLE sync_cursors (
  id TEXT PRIMARY KEY,
  source_account_id TEXT NOT NULL REFERENCES source_accounts(id),
  address_book_id TEXT REFERENCES address_books(id),
  cursor_type TEXT NOT NULL,
  cursor_value TEXT NOT NULL,
  cursor_json TEXT NOT NULL DEFAULT '{}',
  valid_after TEXT,
  updated_at TEXT NOT NULL,
  UNIQUE(source_account_id, address_book_id, cursor_type)
);
```

Cursor examples:

| Provider | cursor_type | cursor_value |
|---|---|---|
| Google | `people_next_sync_token` | token string |
| Microsoft | `graph_delta_link` | full delta URL |
| CardDAV | `webdav_sync_token` | server token |
| CardDAV fallback | `etag_scan` | high-level scan revision |
| macOS helper | `cn_change_history_token` | helper-encoded token |
| Windows helper | `contact_store_change_token` | helper-encoded token |

## outbox_operations

```sql
CREATE TABLE outbox_operations (
  id TEXT PRIMARY KEY,
  source_account_id TEXT NOT NULL REFERENCES source_accounts(id),
  address_book_id TEXT REFERENCES address_books(id),
  operation_type TEXT NOT NULL,
  status TEXT NOT NULL,
  idempotency_key TEXT NOT NULL,
  expected_remote_id TEXT,
  expected_remote_version TEXT,
  canonical_person_id TEXT REFERENCES people(id),
  patch_json TEXT NOT NULL,
  dry_run_summary TEXT NOT NULL,
  reason TEXT,
  created_at TEXT NOT NULL,
  approved_at TEXT,
  pushed_at TEXT,
  error_class TEXT,
  error_message TEXT,
  UNIQUE(source_account_id, idempotency_key)
);
```

## outbox_attempts

```sql
CREATE TABLE outbox_attempts (
  id TEXT PRIMARY KEY,
  outbox_operation_id TEXT NOT NULL REFERENCES outbox_operations(id),
  attempt_number INTEGER NOT NULL,
  status TEXT NOT NULL,
  request_summary_json TEXT NOT NULL,
  response_summary_json TEXT,
  started_at TEXT NOT NULL,
  finished_at TEXT,
  error_class TEXT,
  error_message TEXT
);
```

## Cursor safety rules

- Commit cursors only after raw records for the batch are durably stored.
- Do not advance cursor after normalization failure unless raw storage is complete and the failure is quarantined.
- Do not advance cursor after a provider page fetch if the page was not fully stored.
- Store stale cursor values for debugging instead of overwriting them blindly.
