"""Provider contracts and safe default implementations for Contact CLI."""

from __future__ import annotations

import hashlib
import json
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field
from datetime import UTC, datetime
from enum import StrEnum
from typing import Any, Protocol, runtime_checkable

JsonObject = Mapping[str, Any]


class ProviderName(StrEnum):
    """Built-in provider identifiers."""

    FAKE = "fake"
    GOOGLE = "google"
    MICROSOFT = "microsoft"
    CARDDAV = "carddav"


class SourceMode(StrEnum):
    """Supported source modes for sync planning."""

    READ_ONLY = "read_only"
    BIDIRECTIONAL = "bidirectional"
    PUBLISH = "publish"
    AUTHORITATIVE = "authoritative"
    SHADOW = "shadow"


class OutboxOperationType(StrEnum):
    """Outbound mutation types represented in the local outbox."""

    CREATE = "create"
    UPDATE = "update"
    DELETE = "delete"


class ProviderError(RuntimeError):
    """Base class for provider-domain errors."""


class AuthExpired(ProviderError):
    """Provider credentials expired or were revoked."""


class CursorExpired(ProviderError):
    """Incremental sync cursor is no longer accepted by the provider."""


class RemoteConflict(ProviderError):
    """Remote version changed since the last verified pull."""


class RateLimited(ProviderError):
    """Provider requested backoff."""


class ProviderUnavailable(ProviderError):
    """Provider is temporarily unavailable."""


class UnsupportedCapability(ProviderError):
    """Requested capability is not available for this provider/source."""


class RemoteValidationError(ProviderError):
    """Provider rejected an outbound payload."""


class ProviderWriteDisabled(UnsupportedCapability):
    """Raised when code attempts a remote write before write support is enabled."""

    def __init__(self, provider: str) -> None:
        super().__init__(
            f"Remote writes are disabled for provider '{provider}'. "
            "Use dry-run planning and an approved outbox before enabling writes."
        )


@dataclass(frozen=True, slots=True)
class ProviderCapabilities:
    """Feature flags advertised by a provider adapter."""

    can_read: bool = True
    can_create: bool = False
    can_update: bool = False
    can_delete: bool = False
    supports_delta: bool = False
    supports_etag: bool = False
    supports_groups: bool = False
    supports_photos: bool = False
    supports_notes: bool = False
    supports_birthdays: bool = False
    supports_relationships: bool = False
    supports_multiple_address_books: bool = False
    max_batch_size: int | None = None
    write_rate_limit_hint: str | None = None


@dataclass(frozen=True, slots=True)
class AddressBookRef:
    """Provider address book identifier and display metadata."""

    source_account_id: str
    address_book_id: str
    display_name: str
    metadata: JsonObject = field(default_factory=dict)


@dataclass(frozen=True, slots=True)
class SyncCursor:
    """Opaque provider cursor captured after a successful pull."""

    value: str
    kind: str = "opaque"


@dataclass(frozen=True, slots=True)
class RawContactRecord:
    """Raw provider record captured before normalization."""

    remote_id: str
    remote_version: str | None
    raw_payload: JsonObject | str
    raw_payload_type: str
    content_hash: str
    provider_metadata: JsonObject = field(default_factory=dict)

    @classmethod
    def from_payload(
        cls,
        *,
        remote_id: str,
        remote_version: str | None,
        raw_payload: JsonObject | str,
        raw_payload_type: str,
        provider_metadata: JsonObject | None = None,
    ) -> RawContactRecord:
        """Build a raw record and calculate a deterministic content hash."""
        return cls(
            remote_id=remote_id,
            remote_version=remote_version,
            raw_payload=raw_payload,
            raw_payload_type=raw_payload_type,
            content_hash=content_hash(raw_payload),
            provider_metadata=provider_metadata or {},
        )


@dataclass(frozen=True, slots=True)
class PullDeletion:
    """Tombstone observed during provider pull."""

    remote_id: str
    remote_version: str | None = None
    provider_metadata: JsonObject = field(default_factory=dict)


@dataclass(frozen=True, slots=True)
class PullBatch:
    """Provider pull output consumed by the sync pipeline."""

    source_account_id: str
    address_book_id: str
    records: tuple[RawContactRecord, ...]
    deletions: tuple[PullDeletion, ...] = ()
    new_cursor: SyncCursor | None = None
    provider_warnings: tuple[str, ...] = ()
    fetched_at: datetime = field(default_factory=lambda: datetime.now(UTC))


@dataclass(frozen=True, slots=True)
class OutboxOperation:
    """Local outbox item for a future provider write."""

    operation_id: str
    source_account_id: str
    address_book_id: str
    operation_type: OutboxOperationType
    canonical_person_id: str
    field_patch: JsonObject
    source_version: str | None
    reason: str
    idempotency_key: str
    remote_id: str | None = None
    requires_confirmation: bool = True

    @classmethod
    def create(
        cls,
        *,
        operation_id: str,
        source_account_id: str,
        address_book_id: str,
        operation_type: OutboxOperationType,
        canonical_person_id: str,
        field_patch: JsonObject,
        source_version: str | None,
        reason: str,
        remote_id: str | None = None,
    ) -> OutboxOperation:
        """Create an outbox item with a deterministic idempotency key."""
        key_parts = (
            source_account_id,
            address_book_id,
            operation_type.value,
            canonical_person_id,
            content_hash(field_patch),
            source_version or "",
        )
        return cls(
            operation_id=operation_id,
            source_account_id=source_account_id,
            address_book_id=address_book_id,
            operation_type=operation_type,
            canonical_person_id=canonical_person_id,
            field_patch=field_patch,
            source_version=source_version,
            reason=reason,
            idempotency_key="sha256:" + hashlib.sha256("|".join(key_parts).encode()).hexdigest(),
            remote_id=remote_id,
        )


@dataclass(frozen=True, slots=True)
class PushPlan:
    """Dry-run-safe representation of future provider writes."""

    provider: str
    operations: tuple[OutboxOperation, ...]
    dry_run: bool = True
    requires_confirmation: bool = True


@dataclass(frozen=True, slots=True)
class PushResult:
    """Result of a provider push attempt."""

    provider: str
    accepted_operation_ids: tuple[str, ...]
    rejected_operation_ids: tuple[str, ...] = ()
    warnings: tuple[str, ...] = ()


@runtime_checkable
class ContactProvider(Protocol):
    """Common asynchronous contract implemented by all contact providers."""

    provider: str
    source_account_id: str
    capabilities: ProviderCapabilities

    async def discover(self) -> list[AddressBookRef]: ...

    async def pull_full(self, book: AddressBookRef) -> PullBatch: ...

    async def pull_delta(self, book: AddressBookRef, cursor: SyncCursor) -> PullBatch: ...

    async def plan_push(self, operations: Sequence[OutboxOperation]) -> PushPlan: ...

    async def push(self, plan: PushPlan) -> PushResult: ...


class ReadOnlyProviderBase:
    """Base class for read-only providers with remote writes disabled by default."""

    provider: str
    source_account_id: str
    capabilities: ProviderCapabilities

    def __init__(
        self,
        *,
        provider: str,
        source_account_id: str,
        capabilities: ProviderCapabilities | None = None,
    ) -> None:
        self.provider = provider
        self.source_account_id = source_account_id
        self.capabilities = capabilities or ProviderCapabilities()

    async def plan_push(self, operations: Sequence[OutboxOperation]) -> PushPlan:
        """Return a dry-run push plan while preserving the disabled-write posture."""
        return PushPlan(provider=self.provider, operations=tuple(operations), dry_run=True)

    async def push(self, plan: PushPlan) -> PushResult:
        """Reject all provider writes until the write milestone is explicitly implemented."""
        raise ProviderWriteDisabled(self.provider)


@runtime_checkable
class RawRecordRepository(Protocol):
    """Storage boundary that persists raw pull batches before normalization."""

    async def store_pull_batch(self, batch: PullBatch) -> None: ...


def content_hash(payload: JsonObject | str) -> str:
    """Return a deterministic sha256 hash for JSON-like payloads or text payloads."""
    if isinstance(payload, str):
        encoded = payload.encode()
    else:
        encoded = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode()
    return "sha256:" + hashlib.sha256(encoded).hexdigest()
