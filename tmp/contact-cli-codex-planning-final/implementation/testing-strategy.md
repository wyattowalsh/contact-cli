# Testing Strategy

## Test layers

| Layer | Tests |
|---|---|
| Unit | normalization, scoring, query parsing, conflict logic. |
| Repository | SQLite schema, migrations, FTS, audit, transactions. |
| Service | sync state machine, outbox, dry-run plans. |
| Provider | fake transports and recorded sanitized fixtures. |
| CLI | Typer command smoke tests and JSON contracts. |
| Property | vCard round-trip and normalization invariants. |

## Pytest markers

```toml
[tool.pytest.ini_options]
markers = [
  "integration: tests requiring provider fakes or network-like fixtures",
  "slow: tests that process large fixture sets",
  "native: tests requiring macOS or Windows helpers",
]
addopts = "--strict-markers"
testpaths = ["tests"]
```

## Provider tests

Never use live personal accounts in default CI.

Use:

- Fake HTTP transports.
- Sanitized provider payload fixtures.
- Contract tests for provider adapter outputs.
- Optional manual live-provider test suite gated by environment variables.

## Golden fixtures

Create fixtures for:

- Google Person with multiple emails, phones, orgs, birthdays, memberships.
- Microsoft contact folders and delta pages.
- CardDAV address book with ETags and vCards.
- vCard malformed payloads.
- Duplicate clusters.
- Conflict scenarios.

## Invariants

- Raw records are stored before normalization.
- Cursor is not advanced unless raw storage completed.
- Provider writes are not attempted in read-only mode.
- Dry-run does not mutate provider or canonical state.
- Merge undo restores field provenance.
- Redacted exports contain no tokens or obvious PII.
