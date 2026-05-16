# Milestone Plan

## M0: Bootstrap

Deliver:

- `pyproject.toml`.
- Typer root app.
- Rich console wrapper.
- `ct version`, `ct doctor`, `ct init`.
- Basic tests.

Do not deliver:

- Provider auth.
- Browser cookie code.
- Dedupe.

## M1: Local store

Deliver:

- SQLite engine.
- Alembic setup.
- Initial tables for people, names, contact points, audit.
- `ct add`, `ct show`, `ct search`.
- FTS5 index.

## M2: Imports/exports

Deliver:

- vCard import/export.
- CSV import with mapping.
- Raw source record table.
- Quarantine table.

## M3: Sync planner

Deliver:

- Provider adapter protocol.
- Source account commands.
- Sync plan data structures.
- Raw pull fake provider for tests.
- Outbox table but no real remote writes.

## M4: Google read connector

Deliver:

- OAuth browser flow.
- People API read sync.
- Incremental sync cursor handling.
- Google fixture tests.

## M5: Microsoft read connector

Deliver:

- MSAL browser/device auth.
- Graph contact folder read sync.
- DeltaLink handling.
- Microsoft fixture tests.

## M6: CardDAV read connector

Deliver:

- Discovery.
- ETag scan.
- WebDAV sync-token support.
- vCard normalization.
- CardDAV fake server tests.

## M7: Dedupe review

Deliver:

- Blocking keys.
- RapidFuzz scoring.
- Candidate tables.
- Review workflow.
- Merge and undo.

## M8: Provider writes

Deliver:

- Outbox push engine.
- Google writes.
- Microsoft writes.
- CardDAV writes.
- Conflict review.

## M9: TUI and native helpers

Deliver:

- Textual contact browser.
- macOS helper read-only/shadow.
- Windows helper read-only.

## M10: Advanced features

Deliver only after core reliability:

- Optional dedupe/Splink models.
- Optional Tantivy search.
- Optional embeddings.
- Graph analytics.
