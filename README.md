# Contact CLI

Contact CLI (`ct`) is a local-first contacts management CLI. It is being built around a simple safety model:

```text
provider records -> raw immutable snapshots -> normalized records -> canonical person graph -> sync plans -> audited provider writes
```

## Current status

All waves from the initial planning bundle now have safe local scaffolding. The repository currently includes:

- Python package metadata for `contact-cli`.
- A dependency-light Python CLI entrypoint exposed as `ct`.
- `ct version`, `ct doctor`, `ct init`, local contact CRUD/search, CSV/vCard/JSContact import/export, dedupe review helpers, and fixture-backed provider pull/sync-plan commands.
- Smoke tests for bootstrap, local storage, import/export, JSContact, dedupe review CLI, read-only provider fixtures, dry-run sync planning, assurance checks, search, TUI display helpers, and docs-site constraints.

Current CLI command surface includes `ct version`, `ct doctor`, `ct init`, `ct contact-add`, `ct contact-show`, `ct contact-update`, `ct contact-delete`, `ct contacts`, `ct search`, `ct import-csv`, `ct import-vcard`, `ct import-jscontact`, `ct export-csv`, `ct export-vcard`, `ct export-jscontact`, `ct dedupe-candidates`, `ct dedupe-merge-preview`, `ct dedupe-review`, `ct provider-fixture-pull`, `ct sync-plan-fixture`, and `ct audit-assure`.


## Implemented wave scaffolding

- Local SQLite store and SQLModel repository with raw source records before canonical contact creation.
- CSV, vCard, and JSContact import/export with quarantine for malformed records.
- Deterministic dedupe candidates, audited human review decisions, merge previews, and undo records exposed through safe CLI commands.
- Read-only fake, Google, Microsoft, and CardDAV fixture providers with fixture-pull and dry-run sync planning commands.
- Provider write paths that remain disabled by default and raise safe errors.
- Search wrapper and dependency-free TUI display helper scaffolding.
- Docs-site constraint packet without installing Fumadocs or Next.js.

## Safety rules

- Never read, decrypt, export, replay, scrape, or store browser cookies.
- Browser-assisted OAuth is allowed in future provider waves; cookie extraction is not.
- Provider writes are disabled until outbox, conflict review, dry-run, and fixture tests are complete.
- Raw source records must be stored before normalization in future data waves.
- Provenance must be preserved before canonical merges.

## Development

Use `uv` for local development:

```bash
uv run ruff check
uv run ruff format --check
uv run ty check
uv run pytest
```
