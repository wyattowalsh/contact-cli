"""In-memory fake contact provider for sync planner tests."""

from __future__ import annotations

from contact_cli.providers.base import (
    AddressBookRef,
    ProviderCapabilities,
    PullBatch,
    PullDeletion,
    RawContactRecord,
    ReadOnlyProviderBase,
    SyncCursor,
)


class FakeContactProvider(ReadOnlyProviderBase):
    """Deterministic read-only provider for tests and local dry-runs."""

    def __init__(
        self,
        *,
        source_account_id: str = "fake:personal",
        address_book_id: str = "contacts",
        records: tuple[RawContactRecord, ...] = (),
        deletions: tuple[PullDeletion, ...] = (),
        cursor: SyncCursor | None = None,
    ) -> None:
        super().__init__(
            provider="fake",
            source_account_id=source_account_id,
            capabilities=ProviderCapabilities(
                can_read=True,
                supports_delta=True,
                supports_etag=True,
            ),
        )
        self.address_book_id = address_book_id
        self._records = records
        self._deletions = deletions
        self._cursor = cursor or SyncCursor("fake-cursor-1")

    async def discover(self) -> list[AddressBookRef]:
        return [
            AddressBookRef(
                source_account_id=self.source_account_id,
                address_book_id=self.address_book_id,
                display_name="Fake Contacts",
            )
        ]

    async def pull_full(self, book: AddressBookRef) -> PullBatch:
        return PullBatch(
            source_account_id=self.source_account_id,
            address_book_id=book.address_book_id,
            records=self._records,
            deletions=(),
            new_cursor=self._cursor,
        )

    async def pull_delta(self, book: AddressBookRef, cursor: SyncCursor) -> PullBatch:
        _ = cursor
        return PullBatch(
            source_account_id=self.source_account_id,
            address_book_id=book.address_book_id,
            records=self._records,
            deletions=self._deletions,
            new_cursor=self._cursor,
        )
