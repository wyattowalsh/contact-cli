# Provenance and Audit

## Provenance goals

Users must be able to answer:

- Where did this email address come from?
- Which provider changed this phone number?
- Why were these two records merged?
- What was pushed to Google and when?
- Can I undo a merge or deletion?

## field_provenance

```sql
CREATE TABLE field_provenance (
  id TEXT PRIMARY KEY,
  entity_table TEXT NOT NULL,
  entity_id TEXT NOT NULL,
  field_name TEXT NOT NULL,
  source_record_id TEXT REFERENCES source_records(id),
  source_record_version_id TEXT REFERENCES source_record_versions(id),
  merge_decision_id TEXT REFERENCES merge_decisions(id),
  confidence REAL NOT NULL DEFAULT 1.0,
  provenance_type TEXT NOT NULL, -- source, manual, inferred, merged
  created_at TEXT NOT NULL
);
```

## audit_events

```sql
CREATE TABLE audit_events (
  id TEXT PRIMARY KEY,
  event_type TEXT NOT NULL,
  actor TEXT NOT NULL,
  entity_table TEXT,
  entity_id TEXT,
  source_account_id TEXT REFERENCES source_accounts(id),
  sync_run_id TEXT REFERENCES sync_runs(id),
  outbox_operation_id TEXT REFERENCES outbox_operations(id),
  summary TEXT NOT NULL,
  details_json TEXT NOT NULL DEFAULT '{}',
  created_at TEXT NOT NULL
);
```

## Event types

- `db.init`
- `contact.create`
- `contact.update`
- `contact.delete`
- `contact.restore`
- `source.add`
- `source.auth`
- `sync.start`
- `sync.pull`
- `sync.raw_store`
- `sync.normalize`
- `sync.quarantine`
- `sync.plan`
- `sync.push`
- `sync.complete`
- `dedupe.candidate`
- `dedupe.merge`
- `dedupe.reject`
- `dedupe.undo`
- `export.create`
- `security.redact`

## Redaction rule

Audit summaries may show safe labels, but `details_json` must be redacted by default in CLI output. Use `--show-sensitive` only for local debugging and never in support bundles.
