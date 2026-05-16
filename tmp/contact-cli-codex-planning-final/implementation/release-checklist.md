# Release Checklist

## Pre-release

- `uv sync --locked` succeeds.
- `uv run ruff check` succeeds.
- `uv run ruff format` applied.
- `uv run ty check` succeeds or documented temporary exceptions exist.
- `uv run pytest` succeeds.
- Migration tests pass.
- Redaction tests pass.
- Provider contract tests pass.
- Dependency radar reviewed.
- Browser cookie policy tests pass.

## Security

- No cookie reader dependencies.
- No tokens in logs.
- No secrets in fixtures.
- Support bundle redaction verified.
- OAuth scopes documented.
- Native helper permissions documented.

## Docs

- README updated.
- Install instructions use `uv`.
- Provider setup docs updated.
- Known limitations updated.
- Changelog includes migration notes.

## Packaging

- PyPI package name availability checked.
- Homebrew formula plan checked.
- Shell completions generated.
- Windows install path tested.
- macOS install path tested.
- Linux install path tested.
