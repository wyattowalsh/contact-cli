-- SQLite schema sketch for Contact CLI.
-- Apply with Alembic migrations, not by executing this file directly in production.

PRAGMA foreign_keys = ON;

CREATE TABLE source_accounts (
    id TEXT NOT NULL PRIMARY KEY,
    provider TEXT NOT NULL,
    account_label TEXT NOT NULL,
    account_uid TEXT,
    mode TEXT NOT NULL CHECK (mode IN ('read-only','bidirectional','publish','authoritative','shadow')),
    auth_ref TEXT,
    capabilities_json TEXT NOT NULL DEFAULT '{}' CHECK (json_valid(capabilities_json)),
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    UNIQUE (provider, account_label)
);

CREATE TABLE address_books (
    id TEXT NOT NULL PRIMARY KEY,
    source_account_id TEXT NOT NULL REFERENCES source_accounts(id) ON DELETE CASCADE,
    remote_id TEXT NOT NULL,
    display_name TEXT NOT NULL,
    capabilities_json TEXT NOT NULL DEFAULT '{}' CHECK (json_valid(capabilities_json)),
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    UNIQUE (source_account_id, remote_id)
);

CREATE TABLE sync_runs (
    id TEXT NOT NULL PRIMARY KEY,
    source_account_id TEXT NOT NULL REFERENCES source_accounts(id) ON DELETE CASCADE,
    address_book_id TEXT REFERENCES address_books(id) ON DELETE SET NULL,
    status TEXT NOT NULL,
    started_at TEXT NOT NULL,
    completed_at TEXT,
    stats_json TEXT NOT NULL DEFAULT '{}' CHECK (json_valid(stats_json)),
    error_json TEXT CHECK (error_json IS NULL OR json_valid(error_json))
);

CREATE TABLE sync_states (
    id TEXT NOT NULL PRIMARY KEY,
    source_account_id TEXT NOT NULL REFERENCES source_accounts(id) ON DELETE CASCADE,
    address_book_id TEXT REFERENCES address_books(id) ON DELETE CASCADE,
    cursor_type TEXT NOT NULL,
    cursor_json TEXT NOT NULL CHECK (json_valid(cursor_json)),
    updated_at TEXT NOT NULL,
    UNIQUE (source_account_id, address_book_id, cursor_type)
);

CREATE TABLE source_records (
    id TEXT NOT NULL PRIMARY KEY,
    source_account_id TEXT NOT NULL REFERENCES source_accounts(id) ON DELETE CASCADE,
    address_book_id TEXT REFERENCES address_books(id) ON DELETE SET NULL,
    remote_id TEXT NOT NULL,
    remote_version TEXT,
    raw_payload_json TEXT NOT NULL CHECK (json_valid(raw_payload_json)),
    raw_hash TEXT NOT NULL,
    normalized_payload_json TEXT CHECK (normalized_payload_json IS NULL OR json_valid(normalized_payload_json)),
    normalizer_version TEXT,
    deleted_at TEXT,
    first_seen_at TEXT NOT NULL,
    last_seen_at TEXT NOT NULL,
    last_sync_run_id TEXT REFERENCES sync_runs(id) ON DELETE SET NULL,
    UNIQUE (source_account_id, address_book_id, remote_id)
);

CREATE TABLE canonical_people (
    id TEXT NOT NULL PRIMARY KEY,
    display_name TEXT,
    sort_name TEXT,
    birthday TEXT,
    avatar_ref TEXT,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    deleted_at TEXT
);

CREATE TABLE person_names (
    id TEXT NOT NULL PRIMARY KEY,
    person_id TEXT NOT NULL REFERENCES canonical_people(id) ON DELETE CASCADE,
    kind TEXT NOT NULL DEFAULT 'primary',
    display_name TEXT,
    given_name TEXT,
    family_name TEXT,
    middle_name TEXT,
    prefix TEXT,
    suffix TEXT,
    normalized_full_name TEXT,
    preferred INTEGER NOT NULL DEFAULT 0 CHECK (preferred IN (0,1)),
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);

CREATE TABLE contact_points (
    id TEXT NOT NULL PRIMARY KEY,
    person_id TEXT NOT NULL REFERENCES canonical_people(id) ON DELETE CASCADE,
    kind TEXT NOT NULL CHECK (kind IN ('email','phone','address','url','social','sip','im')),
    label TEXT,
    value TEXT NOT NULL,
    normalized_value TEXT NOT NULL,
    preference_rank INTEGER,
    verified INTEGER NOT NULL DEFAULT 0 CHECK (verified IN (0,1)),
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    deleted_at TEXT
);

CREATE TABLE identity_claims (
    id TEXT NOT NULL PRIMARY KEY,
    person_id TEXT NOT NULL REFERENCES canonical_people(id) ON DELETE CASCADE,
    kind TEXT NOT NULL,
    provider TEXT,
    value TEXT NOT NULL,
    normalized_value TEXT NOT NULL,
    source_record_id TEXT REFERENCES source_records(id) ON DELETE SET NULL,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    UNIQUE (kind, provider, normalized_value)
);

CREATE TABLE organizations (
    id TEXT NOT NULL PRIMARY KEY,
    name TEXT NOT NULL,
    normalized_name TEXT NOT NULL,
    domain TEXT,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    UNIQUE (normalized_name, domain)
);

CREATE TABLE organization_memberships (
    id TEXT NOT NULL PRIMARY KEY,
    person_id TEXT NOT NULL REFERENCES canonical_people(id) ON DELETE CASCADE,
    organization_id TEXT NOT NULL REFERENCES organizations(id) ON DELETE CASCADE,
    title TEXT,
    department TEXT,
    start_date TEXT,
    end_date TEXT,
    current INTEGER NOT NULL DEFAULT 1 CHECK (current IN (0,1)),
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);

CREATE TABLE relationship_edges (
    id TEXT NOT NULL PRIMARY KEY,
    subject_person_id TEXT NOT NULL REFERENCES canonical_people(id) ON DELETE CASCADE,
    object_type TEXT NOT NULL CHECK (object_type IN ('person','organization')),
    object_id TEXT NOT NULL,
    relationship_kind TEXT NOT NULL,
    confidence REAL NOT NULL DEFAULT 1.0 CHECK (confidence >= 0.0 AND confidence <= 1.0),
    source TEXT NOT NULL DEFAULT 'manual',
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    deleted_at TEXT
);

CREATE TABLE notes (
    id TEXT NOT NULL PRIMARY KEY,
    person_id TEXT NOT NULL REFERENCES canonical_people(id) ON DELETE CASCADE,
    body TEXT NOT NULL,
    note_kind TEXT NOT NULL DEFAULT 'manual',
    source_record_id TEXT REFERENCES source_records(id) ON DELETE SET NULL,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    deleted_at TEXT
);

CREATE TABLE interactions (
    id TEXT NOT NULL PRIMARY KEY,
    person_id TEXT NOT NULL REFERENCES canonical_people(id) ON DELETE CASCADE,
    interaction_kind TEXT NOT NULL,
    occurred_at TEXT NOT NULL,
    summary TEXT,
    source_record_id TEXT REFERENCES source_records(id) ON DELETE SET NULL,
    metadata_json TEXT NOT NULL DEFAULT '{}' CHECK (json_valid(metadata_json)),
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);

CREATE TABLE tags (
    id TEXT NOT NULL PRIMARY KEY,
    name TEXT NOT NULL UNIQUE,
    normalized_name TEXT NOT NULL UNIQUE,
    created_at TEXT NOT NULL
);

CREATE TABLE person_tags (
    person_id TEXT NOT NULL REFERENCES canonical_people(id) ON DELETE CASCADE,
    tag_id TEXT NOT NULL REFERENCES tags(id) ON DELETE CASCADE,
    created_at TEXT NOT NULL,
    PRIMARY KEY (person_id, tag_id)
);

CREATE TABLE field_provenance (
    id TEXT NOT NULL PRIMARY KEY,
    entity_type TEXT NOT NULL,
    entity_id TEXT NOT NULL,
    field_path TEXT NOT NULL,
    source_record_id TEXT NOT NULL REFERENCES source_records(id) ON DELETE CASCADE,
    source_field_path TEXT,
    value_hash TEXT NOT NULL,
    confidence REAL NOT NULL DEFAULT 1.0 CHECK (confidence >= 0.0 AND confidence <= 1.0),
    created_at TEXT NOT NULL,
    UNIQUE (entity_type, entity_id, field_path, source_record_id, value_hash)
);

CREATE TABLE dedupe_candidates (
    id TEXT NOT NULL PRIMARY KEY,
    left_person_id TEXT NOT NULL REFERENCES canonical_people(id) ON DELETE CASCADE,
    right_person_id TEXT NOT NULL REFERENCES canonical_people(id) ON DELETE CASCADE,
    strategy TEXT NOT NULL,
    score REAL NOT NULL CHECK (score >= 0.0 AND score <= 1.0),
    status TEXT NOT NULL CHECK (status IN ('new','needs_review','accepted','rejected','superseded')),
    features_json TEXT NOT NULL CHECK (json_valid(features_json)),
    explanation TEXT,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    CHECK (left_person_id <> right_person_id)
);

CREATE TABLE merge_decisions (
    id TEXT NOT NULL PRIMARY KEY,
    winner_person_id TEXT NOT NULL REFERENCES canonical_people(id) ON DELETE CASCADE,
    loser_person_id TEXT NOT NULL REFERENCES canonical_people(id) ON DELETE CASCADE,
    decision_json TEXT NOT NULL CHECK (json_valid(decision_json)),
    reason TEXT NOT NULL,
    decided_by TEXT NOT NULL DEFAULT 'user',
    decided_at TEXT NOT NULL,
    undone_at TEXT,
    CHECK (winner_person_id <> loser_person_id)
);

CREATE TABLE conflicts (
    id TEXT NOT NULL PRIMARY KEY,
    source_account_id TEXT NOT NULL REFERENCES source_accounts(id) ON DELETE CASCADE,
    address_book_id TEXT REFERENCES address_books(id) ON DELETE SET NULL,
    source_record_id TEXT REFERENCES source_records(id) ON DELETE SET NULL,
    field_path TEXT NOT NULL,
    base_value_hash TEXT,
    local_value_json TEXT CHECK (local_value_json IS NULL OR json_valid(local_value_json)),
    remote_value_json TEXT CHECK (remote_value_json IS NULL OR json_valid(remote_value_json)),
    status TEXT NOT NULL CHECK (status IN ('open','resolved','ignored')),
    created_at TEXT NOT NULL,
    resolved_at TEXT
);

CREATE TABLE outbound_mutations (
    id TEXT NOT NULL PRIMARY KEY,
    source_account_id TEXT NOT NULL REFERENCES source_accounts(id) ON DELETE CASCADE,
    address_book_id TEXT REFERENCES address_books(id) ON DELETE SET NULL,
    source_record_id TEXT REFERENCES source_records(id) ON DELETE SET NULL,
    operation TEXT NOT NULL CHECK (operation IN ('create','update','delete')),
    base_remote_version TEXT,
    payload_json TEXT NOT NULL CHECK (json_valid(payload_json)),
    risk TEXT NOT NULL CHECK (risk IN ('low','medium','high')),
    status TEXT NOT NULL CHECK (status IN ('planned','approved','pushing','succeeded','failed','conflict','cancelled')),
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);

CREATE TABLE quarantine_records (
    id TEXT NOT NULL PRIMARY KEY,
    source_account_id TEXT REFERENCES source_accounts(id) ON DELETE SET NULL,
    address_book_id TEXT REFERENCES address_books(id) ON DELETE SET NULL,
    source_record_id TEXT REFERENCES source_records(id) ON DELETE SET NULL,
    stage TEXT NOT NULL,
    reason TEXT NOT NULL,
    payload_preview_json TEXT CHECK (payload_preview_json IS NULL OR json_valid(payload_preview_json)),
    created_at TEXT NOT NULL,
    retried_at TEXT,
    resolved_at TEXT
);

CREATE TABLE audit_events (
    id TEXT NOT NULL PRIMARY KEY,
    event_type TEXT NOT NULL,
    actor TEXT NOT NULL DEFAULT 'user',
    entity_type TEXT,
    entity_id TEXT,
    source_account_id TEXT REFERENCES source_accounts(id) ON DELETE SET NULL,
    sync_run_id TEXT REFERENCES sync_runs(id) ON DELETE SET NULL,
    reason TEXT,
    details_json TEXT NOT NULL DEFAULT '{}' CHECK (json_valid(details_json)),
    created_at TEXT NOT NULL
);

CREATE TABLE search_documents (
    person_id TEXT NOT NULL PRIMARY KEY REFERENCES canonical_people(id) ON DELETE CASCADE,
    body TEXT NOT NULL,
    updated_at TEXT NOT NULL
);

CREATE VIRTUAL TABLE search_documents_fts USING fts5(
    body,
    content='search_documents',
    content_rowid='rowid'
);

CREATE INDEX idx_source_accounts_provider_label ON source_accounts(provider, account_label);
CREATE INDEX idx_address_books_source ON address_books(source_account_id);
CREATE INDEX idx_source_records_remote ON source_records(source_account_id, address_book_id, remote_id);
CREATE INDEX idx_source_records_hash ON source_records(raw_hash);
CREATE INDEX idx_sync_runs_source_started ON sync_runs(source_account_id, started_at);
CREATE INDEX idx_sync_states_source_book ON sync_states(source_account_id, address_book_id, cursor_type);
CREATE INDEX idx_people_sort_name ON canonical_people(sort_name);
CREATE INDEX idx_contact_points_normalized ON contact_points(kind, normalized_value) WHERE deleted_at IS NULL;
CREATE INDEX idx_identity_claims_normalized ON identity_claims(kind, provider, normalized_value);
CREATE INDEX idx_orgs_normalized ON organizations(normalized_name);
CREATE INDEX idx_memberships_person ON organization_memberships(person_id, current);
CREATE INDEX idx_relationship_subject ON relationship_edges(subject_person_id, relationship_kind) WHERE deleted_at IS NULL;
CREATE INDEX idx_notes_person ON notes(person_id, updated_at) WHERE deleted_at IS NULL;
CREATE INDEX idx_interactions_person_time ON interactions(person_id, occurred_at);
CREATE INDEX idx_field_provenance_entity ON field_provenance(entity_type, entity_id, field_path);
CREATE INDEX idx_dedupe_status_score ON dedupe_candidates(status, score);
CREATE INDEX idx_conflicts_status ON conflicts(status, created_at);
CREATE INDEX idx_outbound_status ON outbound_mutations(status, risk, created_at);
CREATE INDEX idx_quarantine_stage ON quarantine_records(stage, created_at);
CREATE INDEX idx_audit_events_created ON audit_events(created_at);
CREATE INDEX idx_audit_events_entity ON audit_events(entity_type, entity_id, created_at);
