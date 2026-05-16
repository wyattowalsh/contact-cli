# Destructive Operations Safety

## Destructive operations

- Delete contact locally.
- Delete provider contact remotely.
- Merge people.
- Publish canonical contact over provider record.
- Bulk import with overwrite mode.
- Purge raw record history.
- Purge audit events.

## Required controls

Every destructive operation must provide:

- Preview.
- Count of affected records.
- Field-level summary when applicable.
- `--dry-run` support.
- Explicit confirmation or `--yes`.
- Audit event.
- Undo path or warning that undo is not available.

## Example preview

```text
Will update google:personal
  3 contacts updated
  0 contacts deleted
  0 contacts created
  2 conflicts skipped

Remote writes require --yes.
```

## Bulk confirmation

For high-risk operations, require typing a phrase unless `--yes --force` is used:

```text
Type DELETE 42 REMOTE CONTACTS to continue:
```

## Safer defaults

- Sync starts read-only until user opts into bidirectional mode.
- Publish mode writes selected views only.
- Deletes are tombstoned locally before purge.
- Remote deletes are disabled until conflict and outbox tests pass.
