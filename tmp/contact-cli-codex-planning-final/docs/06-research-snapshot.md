# Research Snapshot, May 15, 2026

This pack was shaped around current public docs and standards available in mid May 2026.

## Provider facts to preserve

- Google People API supports reading, managing, syncing, creating, updating, and deleting contacts. Updates and deletes require etag-aware concurrency semantics, and Google warns that same-user mutates should be sequential.
- Google incremental contact sync uses sync tokens and can require full resync when a token expires or returns a 410.
- Microsoft Graph exposes contact resources, contact folders, and delta sync for contacts.
- CardDAV is the standards-based vCard-over-WebDAV address book protocol.
- WebDAV sync-token support is standardized separately and may not be available on every CardDAV server.
- JSContact is a JSON representation of contact data, with an RFC-defined conversion relationship to vCard.
- OAuth native app best practice uses an external user-agent, typically the browser, with PKCE. The CLI must not inspect browser cookies.
- Apple supports app-specific passwords for third-party apps that access iCloud contacts and calendars.
- Windows ContactStore APIs exist but may require app capabilities and are best wrapped in a helper rather than treated as a portable Python library.

## Tooling facts to preserve

- `uv` is the required Python package/project manager in this plan.
- Ruff is the linter and formatter.
- `ty` is the type-checking command required by the uploaded python-conventions skill.
- Typer and Rich are the CLI output defaults.
- SQLModel/SQLAlchemy plus Alembic are the DB modeling and migration default.
- SQLite FTS5 is the default local search engine.
- Dedupe, RapidFuzz, and Splink are optional or staged entity-resolution tools, not mandatory for M0.

## Open questions to re-check before implementation

- Whether `dedupe` and Splink optional extras install cleanly on Python 3.13 across macOS, Linux, and Windows.
- Whether the chosen vCard parser fully preserves unknown x-properties and provider-specific extensions.
- Whether Apple CardDAV host discovery remains stable for iCloud accounts.
- Whether the Windows ContactStore helper must be MSIX-packaged for the requested access scope.
- Whether package name and binary name availability have been checked on PyPI, GitHub, Homebrew, npm, and common shells.
