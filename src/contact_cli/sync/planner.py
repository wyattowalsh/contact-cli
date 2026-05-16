"""Dry-run sync planning and raw-record storage orchestration."""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass
from enum import StrEnum
from typing import Protocol

from contact_cli.providers.base import (
    AddressBookRef,
    ContactProvider,
    OutboxOperation,
    OutboxOperationType,
    PullBatch,
    RawRecordRepository,
    SourceMode,
    SyncCursor,
)


class SyncRisk(StrEnum):
    """Coarse risk level for a dry-run sync plan."""

    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


@dataclass(frozen=True, slots=True)
class StoredPullSummary:
    """Summary returned after raw records cross the storage boundary."""

    source_account_id: str
    address_book_id: str
    stored_records: int
    stored_deletions: int
    cursor_value: str | None


@dataclass(frozen=True, slots=True)
class SyncPlan:
    """Human-readable and machine-readable dry-run sync plan."""

    source: str
    mode: SourceMode
    remote_changes: int
    local_canonical_updates: int
    dedupe_candidates: int
    conflicts: int
    outbound_creates: int
    outbound_updates: int
    outbound_deletes: int
    risk: SyncRisk
    requires_confirmation: bool
    dry_run: bool = True

    @property
    def outbound_total(self) -> int:
        """Total number of planned outbound mutations."""
        return self.outbound_creates + self.outbound_updates + self.outbound_deletes


class PullBatchStoreCallback(Protocol):
    """Callback boundary for storing raw batches before normalization."""

    async def __call__(self, batch: PullBatch) -> None: ...


class InMemoryRawRecordRepository:
    """Small repository implementation useful for tests and dry-run demos."""

    def __init__(self) -> None:
        self.batches: list[PullBatch] = []

    async def store_pull_batch(self, batch: PullBatch) -> None:
        self.batches.append(batch)


async def pull_and_store(
    provider: ContactProvider,
    book: AddressBookRef,
    repository: RawRecordRepository | PullBatchStoreCallback,
    *,
    cursor: SyncCursor | None = None,
) -> StoredPullSummary:
    """Pull from a provider and store raw records before any normalization step."""
    if cursor is None:
        batch = await provider.pull_full(book)
    else:
        batch = await provider.pull_delta(book, cursor)

    if isinstance(repository, RawRecordRepository):
        await repository.store_pull_batch(batch)
    else:
        await repository(batch)

    return StoredPullSummary(
        source_account_id=batch.source_account_id,
        address_book_id=batch.address_book_id,
        stored_records=len(batch.records),
        stored_deletions=len(batch.deletions),
        cursor_value=batch.new_cursor.value if batch.new_cursor else None,
    )


class SyncPlanner:
    """Build dry-run plans from pulled records and local outbox items."""

    def create_plan(
        self,
        *,
        provider: ContactProvider,
        mode: SourceMode,
        pull_batch: PullBatch,
        outbox: Sequence[OutboxOperation] = (),
        dedupe_candidates: int = 0,
        conflicts: int = 0,
    ) -> SyncPlan:
        """Create a dry-run plan; this method never writes provider data."""
        outbound_creates = self._count(outbox, OutboxOperationType.CREATE)
        outbound_updates = self._count(outbox, OutboxOperationType.UPDATE)
        outbound_deletes = self._count(outbox, OutboxOperationType.DELETE)
        remote_changes = len(pull_batch.records) + len(pull_batch.deletions)
        local_canonical_updates = len(pull_batch.records)
        risk = self._risk(conflicts=conflicts, outbound_count=len(outbox))
        return SyncPlan(
            source=f"{provider.provider}:{provider.source_account_id}",
            mode=mode,
            remote_changes=remote_changes,
            local_canonical_updates=local_canonical_updates,
            dedupe_candidates=dedupe_candidates,
            conflicts=conflicts,
            outbound_creates=outbound_creates,
            outbound_updates=outbound_updates,
            outbound_deletes=outbound_deletes,
            risk=risk,
            requires_confirmation=len(outbox) > 0 or conflicts > 0,
        )

    @staticmethod
    def _count(outbox: Sequence[OutboxOperation], operation_type: OutboxOperationType) -> int:
        return sum(1 for item in outbox if item.operation_type == operation_type)

    @staticmethod
    def _risk(*, conflicts: int, outbound_count: int) -> SyncRisk:
        if conflicts > 0:
            return SyncRisk.HIGH
        if outbound_count > 0:
            return SyncRisk.MEDIUM
        return SyncRisk.LOW
