# Acceptance Criteria

## Local kernel

- `ct init` creates config, data, and DB paths without needing elevated permissions.
- `ct add`, `ct show`, `ct search`, and `ct export` work offline.
- All local writes create audit events.
- Search returns name, email, phone, organization, tag, and note hits.

## Provider sync

- A sync plan lists creates, updates, deletes, conflicts, and no-ops before writes.
- Provider cursors are persisted per source account and address book.
- Expired or missing cursors trigger full resync without duplicate canonical people.
- Provider writes use etag/changeKey/If-Match where supported.
- Failed remote writes remain visible in the outbox with retry state.

## Dedupe

- Candidate scores are explainable.
- Ambiguous merges require confirmation.
- Reject decisions suppress repeated candidates unless source data materially changes.
- Merge undo restores the pre-merge canonical state and provenance.

## Security and privacy

- OAuth tokens are stored in OS keychain, not plaintext config.
- Browser cookies are never accessed by the CLI.
- Redacted support export removes emails, phones, addresses, tokens, notes, and raw payloads by default.
- Destructive commands support `--dry-run` and require confirmation unless `--yes` is provided.
