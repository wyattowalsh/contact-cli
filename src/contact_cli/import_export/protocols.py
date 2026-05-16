"""Protocols for import/export stores."""

from __future__ import annotations

from typing import Protocol

from contact_cli.domain import Contact, RawRecord, SourceAccount


class ContactImportExportStore(Protocol):
    """Store methods required by file import/export helpers."""

    def upsert_source_account(
        self, provider: str, account_uid: str, display_name: str | None = None
    ) -> SourceAccount: ...

    def insert_raw_record(
        self,
        *,
        source_account_id: int,
        source_record_id: str | None,
        format: str,
        payload: str,
    ) -> RawRecord: ...

    def quarantine_raw_record(self, raw_record_id: int, reason: str) -> RawRecord: ...

    def create_contact(
        self,
        *,
        display_name: str,
        given_name: str | None = None,
        family_name: str | None = None,
        email: str | None = None,
        phone: str | None = None,
        organization: str | None = None,
        notes: str | None = None,
        provenance_raw_record_id: int | None = None,
    ) -> Contact: ...

    def list_contacts(self) -> list[Contact]: ...
