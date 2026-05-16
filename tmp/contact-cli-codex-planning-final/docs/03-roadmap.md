# Roadmap

## M0: Local skeleton

- `uv` project.
- Typer root app.
- Config and keyring abstractions.
- SQLite engine and Alembic.
- Smoke tests and CI commands.

## M1: Local contacts

- Canonical schema.
- CRUD commands.
- FTS5 search.
- Audit events.

## M2: File interoperability

- vCard import/export.
- CSV import/export with mapping files.
- JSContact JSON import/export.
- Raw-record retention for file imports.

## M3: Dedupe baseline

- Normalization pipeline.
- Deterministic matching.
- RapidFuzz scoring.
- Dedupe review commands.
- Merge undo.

## M4: Provider read-only sync

- Google People API.
- Microsoft Graph.
- Generic CardDAV.
- Sync states, cursors, quarantine, and replay.

## M5: Provider writes

- Outbound mutation queue.
- Sync plan UI.
- ETag/change-key handling.
- Conflict review.

## M6: OS helpers and TUI

- macOS Contacts helper read path.
- Windows ContactStore helper read path.
- Textual review TUI.

## M7: Optional intelligence

- Local embeddings.
- Trained dedupe models.
- Interaction timelines.
- MCP local server.
