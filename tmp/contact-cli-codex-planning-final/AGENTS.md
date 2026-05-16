# AGENTS.md

## Mission

Build **Contact CLI**, a local-first contacts management CLI with safe provider sync, canonical person graph modeling, audited dedupe, fast search, and reversible data operations.

## Global rules

1. Prefer local-first storage and explicit user consent.
2. Do not read, decrypt, export, replay, or scrape browser cookies.
3. Pull before push. Never write remote provider records without comparing against the latest known remote version.
4. Store raw source records before normalization.
5. Preserve provenance for every canonical field derived from a provider.
6. Make destructive commands support `--dry-run`; require explicit confirmation for remote writes.
7. Use Python 3.13, uv, src layout, strong typing, Pydantic v2, SQLModel/SQLAlchemy, Alembic, Typer, Rich, Ruff, ty, and pytest unless a doc explicitly overrides this.
8. Keep provider adapters behind a common contract.
9. Do not add telemetry by default.
10. Prefer simple deterministic behavior before optional ML/AI behavior.

## Naming

- Executable: `ct`.
- Python package: `contact_cli`.
- Distribution: `contact-cli`.
- Product label: Contact CLI until external name clearance is done.

## Progressive disclosure for agents

Always read this file and the closest nested `AGENTS.md`. For provider work, read `integrations/AGENTS.md`. For schema work, read `data/AGENTS.md`. For sync/pipeline work, read `pipeline/AGENTS.md`. For task execution, read `codex/AGENTS.md` and the selected `codex/tasks/*.md`.
