"""Read-only fixture-backed provider adapters."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from contact_cli.providers.base import (
    AddressBookRef,
    CursorExpired,
    ProviderCapabilities,
    PullBatch,
    PullDeletion,
    RawContactRecord,
    ReadOnlyProviderBase,
    SyncCursor,
)


class FixtureProvider(ReadOnlyProviderBase):
    """Read-only provider that loads sanitized local fixture data from disk."""

    raw_payload_type = "application/json"

    def __init__(self, *, fixture_path: Path) -> None:
        self.fixture_path = fixture_path
        fixture = self._load_fixture(fixture_path)
        provider = str(fixture["provider"])
        self._fixture = fixture
        capabilities = ProviderCapabilities(
            can_read=True,
            can_create=False,
            can_update=False,
            can_delete=False,
            supports_delta=bool(fixture.get("supports_delta", False)),
            supports_etag=bool(fixture.get("supports_etag", False)),
            supports_groups=bool(fixture.get("supports_groups", False)),
            supports_multiple_address_books=len(fixture.get("address_books", [])) > 1,
        )
        super().__init__(
            provider=provider,
            source_account_id=str(fixture["source_account_id"]),
            capabilities=capabilities,
        )

    async def discover(self) -> list[AddressBookRef]:
        """Return local fixture address books without contacting a provider."""
        return [self._book_ref(book) for book in self._fixture_books()]

    async def pull_full(self, book: AddressBookRef) -> PullBatch:
        """Return all records from the selected local fixture address book."""
        fixture_book = self._find_book(book.address_book_id)
        return self._batch_from_fixture_book(fixture_book, include_delta=False)

    async def pull_delta(self, book: AddressBookRef, cursor: SyncCursor) -> PullBatch:
        """Return fixture delta records or raise when the fixture marks a cursor expired."""
        fixture_book = self._find_book(book.address_book_id)
        expired_cursors = set(fixture_book.get("expired_cursors", []))
        if cursor.value in expired_cursors:
            raise CursorExpired(f"Cursor expired for {self.provider}:{book.address_book_id}")
        return self._batch_from_fixture_book(fixture_book, include_delta=True)

    def _batch_from_fixture_book(self, book: dict[str, Any], *, include_delta: bool) -> PullBatch:
        record_items = list(book.get("records", []))
        deletion_items: list[dict[str, Any]] = []
        new_cursor_value = book.get("full_cursor")

        if include_delta:
            delta = book.get("delta", {})
            record_items = list(delta.get("records", []))
            deletion_items = list(delta.get("deletions", []))
            new_cursor_value = delta.get("new_cursor", new_cursor_value)

        records = tuple(self._record_from_fixture(item) for item in record_items)
        deletions = tuple(
            PullDeletion(
                remote_id=str(item["remote_id"]),
                remote_version=item.get("remote_version"),
                provider_metadata=item.get("provider_metadata", {}),
            )
            for item in deletion_items
        )
        new_cursor = SyncCursor(str(new_cursor_value), kind=str(book.get("cursor_kind", "opaque")))
        return PullBatch(
            source_account_id=self.source_account_id,
            address_book_id=str(book["address_book_id"]),
            records=records,
            deletions=deletions,
            new_cursor=new_cursor,
            provider_warnings=tuple(str(warning) for warning in book.get("provider_warnings", [])),
        )

    def _record_from_fixture(self, item: dict[str, Any]) -> RawContactRecord:
        payload = item["raw_payload"]
        return RawContactRecord.from_payload(
            remote_id=str(item["remote_id"]),
            remote_version=item.get("remote_version"),
            raw_payload=payload,
            raw_payload_type=str(item.get("raw_payload_type", self.raw_payload_type)),
            provider_metadata=item.get("provider_metadata", {}),
        )

    def _fixture_books(self) -> list[dict[str, Any]]:
        return list(self._fixture.get("address_books", []))

    def _find_book(self, address_book_id: str) -> dict[str, Any]:
        for book in self._fixture_books():
            if book.get("address_book_id") == address_book_id:
                return book
        raise KeyError(f"Unknown fixture address book: {address_book_id}")

    def _book_ref(self, book: dict[str, Any]) -> AddressBookRef:
        return AddressBookRef(
            source_account_id=self.source_account_id,
            address_book_id=str(book["address_book_id"]),
            display_name=str(book.get("display_name", book["address_book_id"])),
            metadata=book.get("metadata", {}),
        )

    @staticmethod
    def _load_fixture(fixture_path: Path) -> dict[str, Any]:
        if not fixture_path.is_file():
            raise ValueError(f"Provider fixture must be a local file: {fixture_path}")
        with fixture_path.open(encoding="utf-8") as fixture_file:
            fixture = json.load(fixture_file)
        if not isinstance(fixture, dict):
            raise ValueError("Provider fixture must be a JSON object")
        return fixture


class GoogleFixtureProvider(FixtureProvider):
    """Google People read-only adapter backed exclusively by local fixtures."""

    def __init__(self, *, fixture_path: Path) -> None:
        super().__init__(fixture_path=fixture_path)
        if self.provider != "google":
            raise ValueError("GoogleFixtureProvider requires a google fixture")


class MicrosoftFixtureProvider(FixtureProvider):
    """Microsoft Graph contacts read-only adapter backed exclusively by local fixtures."""

    def __init__(self, *, fixture_path: Path) -> None:
        super().__init__(fixture_path=fixture_path)
        if self.provider != "microsoft":
            raise ValueError("MicrosoftFixtureProvider requires a microsoft fixture")


class CardDavFixtureProvider(FixtureProvider):
    """CardDAV read-only adapter backed exclusively by local vCard fixtures."""

    raw_payload_type = "text/vcard"

    def __init__(self, *, fixture_path: Path) -> None:
        super().__init__(fixture_path=fixture_path)
        if self.provider != "carddav":
            raise ValueError("CardDavFixtureProvider requires a carddav fixture")
