# AGENTS.md

## Mission

Build **Contact CLI**, a local-first contacts management CLI with safe provider sync, canonical person graph modeling, audited dedupe, fast search, and reversible data operations.

## Global rules

1. Prefer local-first storage and explicit user consent.
2. Do not read, decrypt, export, replay, or scrape browser cookies.
3. Browser-assisted OAuth is allowed; cookie extraction is not.
4. Pull before push. Never write remote provider records without comparing against the latest known remote version.
5. Store raw source records before normalization.
6. Preserve provenance for every canonical field derived from a provider.
7. Make destructive commands support `--dry-run`; require explicit confirmation for remote writes.
8. Provider writes stay disabled until the outbox, conflict review, dry-run, and fixture tests are complete.
9. Use Python 3.13, uv, src layout, strong typing, Pydantic v2, SQLModel/SQLAlchemy, Alembic, Typer, Rich, Ruff, ty, and pytest unless a doc explicitly overrides this.
10. Keep provider adapters behind a common contract.
11. Do not add telemetry by default.
12. Prefer simple deterministic behavior before optional ML/AI behavior.
13. Keep docs unversioned unless a task explicitly authorizes a small governance document.

## Naming

- Executable: `ct`.
- Python package: `contact_cli`.
- Distribution: `contact-cli`.
- Product label: Contact CLI until external name clearance is done.

## Progressive disclosure for agents

Always read this file and the closest nested `AGENTS.md`. Treat `TASKGRAPH.yaml` as the authoritative taskgraph. For provider work, read `integrations/AGENTS.md`. For schema work, read `data/AGENTS.md`. For sync/pipeline work, read `pipeline/AGENTS.md`. For task execution, read `codex/AGENTS.md` and the selected `codex/tasks/*.md`.
