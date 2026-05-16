# Requirements

## Functional requirements

- CRUD canonical people, contact points, organizations, notes, tags, and relationships.
- Import vCard, CSV, JSONL, and JSContact.
- Export vCard, CSV, JSONL, JSContact, and Parquet.
- Sync read-only with Google People API, Microsoft Graph, and generic CardDAV.
- Generate provider write plans without applying them.
- Apply approved provider writes with concurrency checks.
- Detect duplicates deterministically and fuzzily.
- Search names, emails, phones, organizations, notes, tags, and source metadata.
- Audit all mutating actions.

## Non-functional requirements

- Local-first operation.
- Offline local search.
- No telemetry by default.
- Secrets never stored in plaintext.
- Provider tests do not require live accounts.
- CLI commands support JSON output when useful.
- Migrations are versioned and reversible where possible.
- Import, normalization, dedupe, and sync are replayable.

## Safety requirements

- No cookie extraction or replay.
- No headless login scraping.
- No silent remote deletes.
- No ambiguous auto-merge.
- No unredacted tokens in logs.
- No contact enrichment upload without explicit opt-in.
