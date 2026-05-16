# Sync Engine

## State machine

```text
idle
  -> discovering
  -> pulling
  -> storing_raw
  -> normalizing
  -> validating
  -> matching
  -> planning_local_changes
  -> applying_local_changes
  -> planning_remote_changes
  -> pushing
  -> verifying
  -> checkpointing
  -> complete
```

Failure states:

```text
auth_failed
cursor_expired
remote_conflict
rate_limited
provider_unavailable
validation_failed
quarantined
aborted
```

## Data pipeline contract

Each stage has a typed input, typed output, checkpoint, and audit boundary.

| Stage | Input | Output | Checkpoint |
|---|---|---|---|
| discover | source account | address books | address book metadata |
| pull | address book and cursor | raw remote records | provider cursor or scan marker |
| store raw | pull batch | source record versions | raw content hash |
| normalize | raw versions | normalized facts | normalizer version |
| validate | facts | valid facts or quarantine | validation result |
| match | valid facts | person links/candidates | matcher version |
| merge | candidates | canonical updates | merge decision id |
| publish | canonical changes | outbox operations | outbox id |
| push | outbox operations | provider write results | remote version |

## Pull-first rule

Before any remote write, the engine must pull or verify the latest remote version for affected records. This prevents overwriting concurrent remote edits.

## Idempotency

Idempotency keys should be deterministic over:

```text
source_account_id + address_book_id + operation_type + canonical_person_id + field_patch_hash + source_version
```

A retried write with the same idempotency key must not create duplicate remote contacts.

## Cursor handling

- Google: store the sync token returned after full or incremental sync. Treat token expiration as a full-sync trigger.
- Microsoft Graph: persist the full `@odata.deltaLink`, not just a parsed token.
- CardDAV: store WebDAV sync-token when supported, else store href and ETag scan state.
- Native helpers: store native change tokens when available, else full scan with content hashes.
- File imports: store file content hash, import time, and mapping version.

## Full resync behavior

Full resync does not mean re-create everything. It means:

1. Pull all remote records.
2. Store fresh source record versions.
3. Mark records absent from the remote collection as tombstoned if the provider confirms complete enumeration.
4. Re-run normalization and matching.
5. Preserve canonical merge decisions unless contradicted by explicit source deletion.

## Backpressure and rate limits

- Provider writes are sequential per account when provider docs recommend it.
- Read pulls may page concurrently only when provider rate limits and ordering allow it.
- Retries use bounded exponential backoff with jitter.
- Long sync runs update progress checkpoints after every page or batch.

## Dry-run plan shape

```text
Source: google:personal
Mode: bidirectional
Remote changes: 37
Local canonical updates: 24
Dedupe candidates: 8
Conflicts: 2
Outbound creates: 0
Outbound updates: 3
Outbound deletes: 0
Risk: medium
Requires confirmation: yes
```
