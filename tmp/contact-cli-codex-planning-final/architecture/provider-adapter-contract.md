# Provider Adapter Contract

Every provider implements the same conceptual contract.

```python
from typing import Protocol

class ContactSource(Protocol):
    provider: str

    async def discover(self) -> list[AddressBookRef]: ...
    async def pull_full(self, book: AddressBookRef) -> PullBatch: ...
    async def pull_delta(self, book: AddressBookRef, cursor: SyncCursor) -> PullBatch: ...
    async def plan_push(self, operations: list[OutboxOperation]) -> PushPlan: ...
    async def push(self, plan: PushPlan) -> PushResult: ...
```

## PullBatch contract

A pull batch contains:

- `source_account_id`
- `address_book_id`
- `records`
- `deletions`
- `new_cursor`
- `provider_warnings`
- `fetched_at`

Each record contains:

- `remote_id`
- `remote_version`
- `raw_payload`
- `raw_payload_type`
- `content_hash`
- `provider_metadata`

## Provider capabilities

Adapters must expose capabilities:

```text
can_read
can_create
can_update
can_delete
supports_delta
supports_etag
supports_groups
supports_photos
supports_notes
supports_birthdays
supports_relationships
supports_multiple_address_books
max_batch_size
write_rate_limit_hint
```

## Source modes

| Mode | Meaning |
|---|---|
| `read_only` | Pull and normalize only. Never write remote. |
| `bidirectional` | Pull, plan, and push approved changes. |
| `publish` | Push selected canonical contacts into this source. |
| `authoritative` | Source wins for selected fields, with explicit config. |
| `shadow` | Index for visibility. Do not merge or write by default. |

## Push safety

All push operations must include:

- Idempotency key.
- Last-seen remote version if available.
- Field-level change summary.
- Source account and address book IDs.
- Operation reason.
- Dry-run rendering.

## Error classes

Provider adapters translate remote errors into domain errors:

| Error | Meaning |
|---|---|
| `AuthExpired` | Token/credential expired or revoked. |
| `CursorExpired` | Incremental sync state is invalid. Full sync required. |
| `RemoteConflict` | Remote version changed since last pull. |
| `RateLimited` | Provider asked us to slow down. |
| `ProviderUnavailable` | Temporary provider outage or network issue. |
| `UnsupportedCapability` | Requested write not supported by source. |
| `RemoteValidationError` | Provider rejected payload shape or field value. |

Provider-specific raw error payloads are stored in sync audit details but not shown unredacted by default.
