# System Architecture

## Layers

```text
CLI/TUI commands
  -> application services
    -> domain services
      -> repositories
        -> SQLite and local files
      -> provider adapter contracts
        -> external APIs, CardDAV, native helpers
```

## Core modules

| Module | Responsibility |
|---|---|
| `cli` | Typer commands, argument parsing, Rich output. |
| `config` | Settings, paths, source account config, profiles. |
| `domain` | Pydantic models and pure logic. |
| `db` | Engine, SQLModel models, migrations, repositories. |
| `sync` | Sync state machine, plans, outbox, retries. |
| `providers` | Google, Microsoft, CardDAV, importers, native helper clients. |
| `dedupe` | Candidate generation, scoring, review, merge decisions. |
| `search` | FTS index, ranking, snippets, optional backends. |
| `security` | Keyring, redaction, permission checks, auth policy. |
| `audit` | Durable audit events and support bundles. |

## Boundaries

Provider adapters must not:

- Mutate canonical tables directly.
- Own dedupe decisions.
- Read browser cookies.
- Hide sync cursors in private files.
- Drop unknown provider fields.

Repositories must not:

- Call external provider APIs.
- Apply provider-specific semantics outside provider metadata tables.

CLI commands must not:

- Build SQL manually.
- Call provider SDKs directly.
- Perform destructive operations without service-layer planning.

## Canonical flow

```text
source adapter pull
  -> source_record append
  -> normalization service
  -> validation or quarantine
  -> match/dedupe service
  -> canonical graph update
  -> search index update
  -> audit event
```

## Remote write flow

```text
user command
  -> local mutation plan
  -> sync outbox operation
  -> dry-run render
  -> explicit approval
  -> provider adapter push
  -> verify and store returned raw record
  -> audit event
```
