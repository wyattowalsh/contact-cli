# Index Plan

## Core indexes

```sql
CREATE INDEX idx_source_records_account_book ON source_records(source_account_id, address_book_id);
CREATE INDEX idx_source_records_remote ON source_records(source_account_id, address_book_id, remote_id);
CREATE INDEX idx_source_records_hash ON source_records(raw_hash);
CREATE INDEX idx_source_record_versions_record ON source_record_versions(source_record_id, fetched_at);

CREATE INDEX idx_people_display_name ON people(display_name);
CREATE INDEX idx_people_deleted ON people(deleted_at);

CREATE INDEX idx_contact_points_person ON contact_points(person_id);
CREATE INDEX idx_contact_points_kind_norm ON contact_points(kind, normalized_value);
CREATE INDEX idx_contact_points_deleted ON contact_points(deleted_at);

CREATE INDEX idx_names_person ON names(person_id);
CREATE INDEX idx_names_display ON names(display);

CREATE INDEX idx_orgs_norm ON organizations(normalized_name);
CREATE INDEX idx_memberships_person ON organization_memberships(person_id);
CREATE INDEX idx_memberships_org ON organization_memberships(organization_id);

CREATE INDEX idx_merge_candidates_status_score ON merge_candidates(status, score DESC);
CREATE INDEX idx_sync_runs_source_started ON sync_runs(source_account_id, started_at DESC);
CREATE INDEX idx_outbox_status_source ON outbox_operations(status, source_account_id, created_at);
CREATE INDEX idx_audit_events_created ON audit_events(created_at DESC);
```

## FTS5 search table

```sql
CREATE VIRTUAL TABLE search_documents USING fts5(
  person_id UNINDEXED,
  display_name,
  names,
  organizations,
  contact_points,
  tags,
  notes,
  source_labels,
  tokenize = 'unicode61 remove_diacritics 2'
);
```

## Search ranking

Suggested field weights:

| Field | Weight |
|---|---:|
| display_name | 10 |
| names | 8 |
| contact_points | 7 |
| organizations | 5 |
| tags | 4 |
| source_labels | 2 |
| notes | 1 |

## Index maintenance

- Rebuild FTS after migrations that affect searchable fields.
- Update FTS incrementally after local canonical changes.
- Keep a search index version in metadata.
- Add a `ct search rebuild` command.

## Over-indexing guard

Do not add speculative indexes. Add only for:

- Required uniqueness.
- Foreign key traversal used by known queries.
- Frequent filters in command workflows.
- Sync record lookup by provider identity.
