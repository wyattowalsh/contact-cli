# Task 001: Bootstrap CLI

## Goal

Create the initial Python project and CLI skeleton.

## Read

- `AGENTS.md`
- `implementation/AGENTS.md`
- `implementation/stack.md`
- `implementation/package-layout.md`

## Implement

- `pyproject.toml`
- `src/contact_cli/app.py`
- root Typer app
- `ct version`
- `ct doctor`
- `ct init`
- basic config/data path creation
- smoke tests

## Do not implement

- Provider auth.
- Provider sync.
- Browser cookie extraction.
- Database schema beyond optional placeholder init.

## Validation

```bash
uv run ruff check
uv run ruff format
uv run ty check
uv run pytest
```
