# Observability

## Local observability goals

- Explain what happened during sync.
- Debug provider failures without exposing secrets.
- Show progress for long imports.
- Produce redacted support bundles.

## Logs

Use Loguru, but centralize redaction before output.

Log levels:

- INFO: command start/finish, sync stage summaries.
- WARNING: provider limitations, skipped records, expired cursors.
- ERROR: failed operations with redacted details.
- DEBUG: local-only detailed traces, still redacted.

## Metrics

Store sync stats in `sync_runs.stats_json`:

- records fetched.
- records changed.
- records deleted.
- records quarantined.
- candidates generated.
- conflicts generated.
- outbox operations created.
- remote writes attempted.
- remote writes succeeded/failed.

## Doctor command

```bash
ct doctor
ct doctor --provider google:personal
ct doctor --db
ct doctor --secrets
```

Checks:

- DB reachable.
- Migrations current.
- FTS5 available.
- Keyring available.
- Provider credentials present.
- Provider scopes match source mode.
- Dependency versions.
- Native helper status.

## Support bundle

```bash
ct export support-bundle --redact
```

Contents:

- Version.
- Platform.
- DB schema version.
- Redacted config.
- Sync run summaries.
- Error classes.
- Dependency list.
- No tokens or raw contacts by default.
