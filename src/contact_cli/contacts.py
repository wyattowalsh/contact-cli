"""Contact service helpers shared by the CLI and tests."""

from __future__ import annotations

from typing import Protocol

from contact_cli.domain import Contact, OperationResult, OperationStatus


class ContactRepository(Protocol):
    """Small repository protocol used by contact services."""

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

    def get_contact(self, contact_id: int) -> Contact: ...

    def update_contact(self, contact_id: int, **fields: str | None) -> Contact: ...

    def delete_contact(self, contact_id: int, *, dry_run: bool = True) -> bool: ...

    def list_contacts(self) -> list[Contact]: ...

    def search_contacts(self, query: str) -> list[Contact]: ...


class ContactService:
    """Safe local contact service; it never talks to providers."""

    def __init__(self, repository: ContactRepository) -> None:
        self.repository = repository

    def add_contact(
        self,
        *,
        display_name: str,
        email: str | None = None,
        phone: str | None = None,
        organization: str | None = None,
        notes: str | None = None,
    ) -> Contact:
        """Add a local contact after validating the display name."""
        if not display_name.strip():
            raise ValueError("display_name is required")
        return self.repository.create_contact(
            display_name=display_name,
            email=email,
            phone=phone,
            organization=organization,
            notes=notes,
        )

    def get_contact(self, contact_id: int) -> Contact:
        """Return a local contact."""
        return self.repository.get_contact(contact_id)

    def update_contact(self, contact_id: int, **fields: str | None) -> Contact:
        """Update a local contact without provider writes."""
        return self.repository.update_contact(contact_id, **fields)

    def delete_contact(self, contact_id: int, *, dry_run: bool = True) -> OperationResult:
        """Delete a local contact, requiring explicit non-dry-run execution."""
        applied = self.repository.delete_contact(contact_id, dry_run=dry_run)
        if applied:
            return OperationResult(OperationStatus.APPLIED, "local contact deleted", 1)
        return OperationResult(OperationStatus.PLANNED, "dry-run local contact delete", 0)

    def list_contacts(self) -> list[Contact]:
        """List local contacts."""
        return self.repository.list_contacts()

    def search(self, query: str) -> list[Contact]:
        """Search local contacts."""
        return self.repository.search_contacts(query)

    def summarize(self) -> OperationResult:
        """Return a compact operation result for local contact state."""
        count = len(self.repository.list_contacts())
        return OperationResult(OperationStatus.APPLIED, "local contacts loaded", count)
