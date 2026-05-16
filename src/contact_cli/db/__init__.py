"""SQLite-backed local stores."""

from contact_cli.db.sqlmodel_store import SQLModelContactStore
from contact_cli.db.store import ContactStore

__all__ = ["ContactStore", "SQLModelContactStore"]
