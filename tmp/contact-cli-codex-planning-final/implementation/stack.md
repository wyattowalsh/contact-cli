# Stack

Applied skill: `python-conventions`.

## Runtime

- Python 3.13 target unless a dependency forces a temporary downgrade.
- `uv` for package management and command execution.
- Typer for CLI.
- Rich for terminal output.
- Textual as optional TUI extra.
- Pydantic v2 and Pydantic Settings for domain/config models.
- SQLModel/SQLAlchemy for database models and repositories.
- Alembic for migrations.
- SQLite with FTS5 for default storage/search.

## Provider/networking

- `httpx` for HTTP clients where SDKs are not required.
- `tenacity` for bounded retries with backoff and jitter.
- Google auth/client libraries for People API.
- MSAL for Microsoft identity.
- Custom CardDAV over `httpx` plus XML parsing, or a carefully reviewed CardDAV client if it preserves needed semantics.
- Native helpers for macOS and Windows.

## Normalization and dedupe

- `phonenumbers` for phone parsing.
- `email-validator` for email validation.
- `rapidfuzz` for fuzzy string scoring.
- `dedupe` optional extra for active-learning entity resolution.
- Splink optional extra for larger probabilistic linkage.
- libpostal optional extra only if installation complexity is acceptable.

## Logging and UX

- Loguru for application logging.
- Rich for tables, panels, diffs, and progress.
- tqdm only for non-Rich batch progress if needed.

## Validation commands

```bash
uv run ruff check
uv run ruff format
uv run ty check
uv run pytest
```

## pyproject principles

- Keep all tool config in `pyproject.toml`.
- Define extras: `google`, `microsoft`, `carddav`, `tui`, `dedupe`, `splink`, `native`, `encryption`, `dev`.
- Avoid installing optional heavy dependencies by default.
