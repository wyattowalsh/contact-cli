# Schema Plan

Applied skill: `database-architect`.

## Modeling posture

Normalize to a graph-like relational model. Do not put every contact in one table. Use separate tables for identities, contact points, organizations, relationships, notes, raw records, provenance, sync state, and audit events.

## Core tables

### source_accounts

```sql
CREATE TABLE source_accounts (
  id TEXT PRIMARY KEY,
  provider TEXT NOT NULL,
  account_label TEXT NOT NULL,
  account_subject TEXT,
  mode TEXT NOT NULL,
  auth_ref TEXT,
  capabilities_json TEXT NOT NULL DEFAULT '{}',
  created_at TEXT NOT NULL,
  updated_at TEXT NOT NULL,
  UNIQUE(provider, account_label)
);
```

### address_books

```sql
CREATE TABLE address_books (
  id TEXT PRIMARY KEY,
  source_account_id TEXT NOT NULL REFERENCES source_accounts(id),
  remote_id TEXT NOT NULL,
  display_name TEXT NOT NULL,
  remote_url TEXT,
  capabilities_json TEXT NOT NULL DEFAULT '{}',
  deleted_at TEXT,
  created_at TEXT NOT NULL,
  updated_at TEXT NOT NULL,
  UNIQUE(source_account_id, remote_id)
);
```

### source_records

```sql
CREATE TABLE source_records (
  id TEXT PRIMARY KEY,
  source_account_id TEXT NOT NULL REFERENCES source_accounts(id),
  address_book_id TEXT REFERENCES address_books(id),
  remote_id TEXT NOT NULL,
  remote_version TEXT,
  raw_payload_type TEXT NOT NULL,
  raw_payload TEXT NOT NULL,
  raw_hash TEXT NOT NULL,
  normalized_payload TEXT,
  normalizer_version TEXT,
  first_seen_at TEXT NOT NULL,
  last_seen_at TEXT NOT NULL,
  deleted_at TEXT,
  UNIQUE(source_account_id, address_book_id, remote_id)
);
```

### source_record_versions

```sql
CREATE TABLE source_record_versions (
  id TEXT PRIMARY KEY,
  source_record_id TEXT NOT NULL REFERENCES source_records(id),
  remote_version TEXT,
  raw_payload_type TEXT NOT NULL,
  raw_payload TEXT NOT NULL,
  raw_hash TEXT NOT NULL,
  fetched_at TEXT NOT NULL,
  sync_run_id TEXT,
  UNIQUE(source_record_id, raw_hash)
);
```

### people

```sql
CREATE TABLE people (
  id TEXT PRIMARY KEY,
  display_name TEXT NOT NULL,
  sort_name TEXT,
  primary_organization_id TEXT REFERENCES organizations(id),
  primary_title TEXT,
  created_at TEXT NOT NULL,
  updated_at TEXT NOT NULL,
  deleted_at TEXT
);
```

### names

```sql
CREATE TABLE names (
  id TEXT PRIMARY KEY,
  person_id TEXT NOT NULL REFERENCES people(id),
  kind TEXT NOT NULL,
  display TEXT NOT NULL,
  given TEXT,
  family TEXT,
  middle TEXT,
  prefix TEXT,
  suffix TEXT,
  locale TEXT,
  preference INTEGER NOT NULL DEFAULT 0,
  created_at TEXT NOT NULL,
  updated_at TEXT NOT NULL
);
```

### contact_points

```sql
CREATE TABLE contact_points (
  id TEXT PRIMARY KEY,
  person_id TEXT NOT NULL REFERENCES people(id),
  kind TEXT NOT NULL,              -- email, phone, address, url, username, impp
  value TEXT NOT NULL,
  normalized_value TEXT,
  label TEXT,
  preference INTEGER NOT NULL DEFAULT 0,
  is_primary INTEGER NOT NULL DEFAULT 0,
  verified_at TEXT,
  created_at TEXT NOT NULL,
  updated_at TEXT NOT NULL,
  deleted_at TEXT,
  UNIQUE(person_id, kind, normalized_value)
);
```

### organizations and memberships

```sql
CREATE TABLE organizations (
  id TEXT PRIMARY KEY,
  name TEXT NOT NULL,
  normalized_name TEXT,
  domain TEXT,
  created_at TEXT NOT NULL,
  updated_at TEXT NOT NULL,
  UNIQUE(normalized_name, domain)
);

CREATE TABLE organization_memberships (
  id TEXT PRIMARY KEY,
  person_id TEXT NOT NULL REFERENCES people(id),
  organization_id TEXT NOT NULL REFERENCES organizations(id),
  title TEXT,
  role TEXT,
  start_date TEXT,
  end_date TEXT,
  is_current INTEGER NOT NULL DEFAULT 1,
  created_at TEXT NOT NULL,
  updated_at TEXT NOT NULL
);
```

### relationships

```sql
CREATE TABLE relationships (
  id TEXT PRIMARY KEY,
  subject_person_id TEXT NOT NULL REFERENCES people(id),
  object_person_id TEXT REFERENCES people(id),
  object_organization_id TEXT REFERENCES organizations(id),
  relationship_type TEXT NOT NULL,
  confidence REAL NOT NULL DEFAULT 1.0,
  note TEXT,
  created_at TEXT NOT NULL,
  updated_at TEXT NOT NULL
);
```

### notes and interactions

```sql
CREATE TABLE notes (
  id TEXT PRIMARY KEY,
  person_id TEXT NOT NULL REFERENCES people(id),
  body TEXT NOT NULL,
  source TEXT NOT NULL DEFAULT 'manual',
  created_at TEXT NOT NULL,
  updated_at TEXT NOT NULL,
  deleted_at TEXT
);

CREATE TABLE interactions (
  id TEXT PRIMARY KEY,
  person_id TEXT NOT NULL REFERENCES people(id),
  kind TEXT NOT NULL,
  occurred_at TEXT NOT NULL,
  summary TEXT,
  source_record_id TEXT REFERENCES source_records(id),
  created_at TEXT NOT NULL
);
```

## Dedupe tables

```sql
CREATE TABLE merge_candidates (
  id TEXT PRIMARY KEY,
  candidate_key TEXT NOT NULL,
  person_a_id TEXT NOT NULL REFERENCES people(id),
  person_b_id TEXT NOT NULL REFERENCES people(id),
  score REAL NOT NULL,
  evidence_json TEXT NOT NULL,
  status TEXT NOT NULL DEFAULT 'pending',
  matcher_version TEXT NOT NULL,
  created_at TEXT NOT NULL,
  updated_at TEXT NOT NULL,
  UNIQUE(candidate_key, matcher_version)
);

CREATE TABLE merge_decisions (
  id TEXT PRIMARY KEY,
  decision_type TEXT NOT NULL, -- merge, reject, defer, undo
  primary_person_id TEXT NOT NULL REFERENCES people(id),
  secondary_person_id TEXT REFERENCES people(id),
  candidate_id TEXT REFERENCES merge_candidates(id),
  evidence_json TEXT NOT NULL,
  decided_by TEXT NOT NULL,
  decided_at TEXT NOT NULL,
  undone_at TEXT
);
```

## Sync tables

See `sync-state.md` for detailed sync tables.

## Audit and provenance tables

See `provenance-audit.md` and `event-log.md`.
