"""Search helpers for Contact CLI."""

from __future__ import annotations

from contact_cli.db import ContactStore
from contact_cli.domain import Contact


def search_contacts(store: ContactStore, query: str) -> list[Contact]:
    """Search contacts through the local store only."""
    return store.search_contacts(query)


__all__ = ["search_contacts"]
