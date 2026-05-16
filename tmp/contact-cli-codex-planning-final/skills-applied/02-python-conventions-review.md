# Python Conventions Review

## Applied hard requirements

- Use `uv` for package operations.
- Use `uv run` for commands.
- Keep config in `pyproject.toml`.
- Use Ruff for lint and format.
- Use `uv run ty check` for type checks.
- Use pytest for tests.

## Design impact

- Planning docs include a pyproject template.
- Dependency radar separates defaults from extras.
- Validation gates are listed in every implementation task.
- No `pip install` instructions are used as project defaults.

## Watchouts

- Optional native dependencies may not support Python 3.13 on every platform.
- Do not allow provider SDKs to sprawl into CLI command modules.
- Keep integration tests gated from normal CI.
