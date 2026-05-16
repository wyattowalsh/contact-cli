# Taskgraph Progress

`TASKGRAPH.yaml` is the authoritative taskgraph. This document is the short human projection for the current v1 implementation.

## Non-negotiables

- Never read, decrypt, export, replay, scrape, or store browser cookies.
- Browser-assisted OAuth is allowed; cookie extraction is not.
- Pull before push; raw records before normalization; provenance before merge.
- Provider writes stay disabled until outbox, conflict review, dry-run, and fixture tests are complete.
- This v1 builds the current schema in place; no legacy migration or compatibility layer is maintained yet.

## Progress by wave

| Wave | Name | Status | Implemented in v1 | Remaining / gated |
| --- | --- | --- | --- | --- |
| 0 | sanity | Completed | Taskgraph, OpenSpec placeholder, tooling, security, docs-site constraints. | None. |
| 1 | bootstrap-cli | Completed | Typer/Rich CLI, paths, doctor/init/status, local CRUD/search, import/export, dedupe review, fixture sync commands. | UX polish. |
| 2 | local-store | Completed for v1 | SQLModel and stdlib SQLite stores, source accounts, raw records, canonical contact projection, audit events, FTS/fallback search, dry-run outbox. | Richer canonical person graph and field-level provenance tables. |
| 3 | import-export | Completed for v1 | Raw-first CSV, vCard, and JSContact import/export; malformed records are quarantined. | Lossless advanced vCard/JSContact preservation. |
| 4 | sync-planner | Completed for v1 | Provider protocol, fake provider, raw pull boundary, dry-run sync plan, fixture sync-plan CLI. | Persisted live sync cursors. |
| 5 | provider-readonly-fixtures | Completed with fixture scope | Google, Microsoft, and CardDAV sanitized fixtures, full/delta/cursor-expiry modeling, fixture pull CLI. | Live OAuth/API reads remain blocked until a dedicated provider task. |
| 6 | dedupe-review | Completed for v1 | Blocking, deterministic scoring, candidates, merge preview, reviewer decisions, audit event recording, CLI. | Calibrated RapidFuzz thresholds and persisted candidate queue. |
| 7 | provider-writes | Safety gate complete; writes disabled | Outbox shape, disabled provider push contract, dry-run outbound counts, confirmation/risk model in plans. | Actual provider writes remain blocked. |
| 8 | tui-and-docs-site | Completed constraints/minimal review UI | Dependency-free review display helpers and docs-site route constraints covering the expanded command surface. | Full Textual app and real Fumadocs/Next scaffold remain future tasks. |

## Validation

The default validation set is:

```bash
uv run ruff check
uv run ruff format --check
uv run ty check
uv run pytest
```

The current suite covers the v1 assurance checks and 39 tests across CLI, local stores, raw-first import/export, JSContact, dedupe review, provider fixtures, dry-run sync planning, no-warning assurance, search/TUI helpers, security/redaction, and docs-site constraints.

`ct audit-assure --json` is the local no-network assurance gate and is expected to report `status=passed`, empty warnings, and empty errors.
