"""SQLite local store for raw source records, contacts, audit, and outbox state."""

from __future__ import annotations

import hashlib
import json
import sqlite3
from collections.abc import Iterable
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from contact_cli.domain import Contact, RawRecord, SourceAccount


def _utc_now() -> str:
    return datetime.now(UTC).isoformat(timespec="seconds")


class ContactStore:
    """A deterministic stdlib-only SQLite repository for local contact data."""

    def __init__(self, database_path: str | Path) -> None:
        self.database_path = Path(database_path)
        self.database_path.parent.mkdir(parents=True, exist_ok=True)
        self._connection = sqlite3.connect(self.database_path)
        self._connection.row_factory = sqlite3.Row
        self._connection.execute("PRAGMA foreign_keys = ON")

    def close(self) -> None:
        """Close the underlying SQLite connection."""
        self._connection.close()

    def __enter__(self) -> ContactStore:
        return self

    def __exit__(self, *exc_info: object) -> None:
        self.close()

    def initialize(self) -> None:
        """Create the local-first schema if it does not already exist."""
        self._connection.executescript(
            """
            PRAGMA user_version = 1;
            CREATE TABLE IF NOT EXISTS source_accounts (
                id INTEGER PRIMARY KEY,
                provider TEXT NOT NULL,
                account_uid TEXT NOT NULL,
                display_name TEXT,
                created_at TEXT NOT NULL,
                UNIQUE(provider, account_uid)
            );

            CREATE TABLE IF NOT EXISTS raw_records (
                id INTEGER PRIMARY KEY,
                source_account_id INTEGER NOT NULL REFERENCES source_accounts(id),
                source_record_id TEXT,
                format TEXT NOT NULL,
                payload TEXT NOT NULL,
                content_hash TEXT NOT NULL,
                imported_at TEXT NOT NULL,
                quarantined_at TEXT,
                quarantine_reason TEXT
            );

            CREATE TABLE IF NOT EXISTS contacts (
                id INTEGER PRIMARY KEY,
                display_name TEXT NOT NULL,
                given_name TEXT,
                family_name TEXT,
                email TEXT,
                phone TEXT,
                organization TEXT,
                notes TEXT,
                provenance_raw_record_id INTEGER REFERENCES raw_records(id),
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS audit_events (
                id INTEGER PRIMARY KEY,
                event_type TEXT NOT NULL,
                entity_type TEXT NOT NULL,
                entity_id INTEGER,
                message TEXT NOT NULL,
                payload_json TEXT NOT NULL,
                created_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS outbox (
                id INTEGER PRIMARY KEY,
                operation TEXT NOT NULL,
                entity_type TEXT NOT NULL,
                entity_id INTEGER,
                payload_json TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'pending',
                created_at TEXT NOT NULL
            );
            """
        )
        self._initialize_fts()
        self._connection.commit()

    def _initialize_fts(self) -> None:
        """Create the FTS5 index when SQLite was built with FTS5 support."""
        try:
            self._connection.execute(
                """
                CREATE VIRTUAL TABLE IF NOT EXISTS contacts_fts USING fts5(
                    contact_id UNINDEXED, display_name, given_name, family_name, email, phone,
                    organization, notes
                )
                """
            )
        except sqlite3.OperationalError:
            self._connection.execute(
                """
                CREATE TABLE IF NOT EXISTS contacts_fts_unavailable (
                    reason TEXT NOT NULL DEFAULT 'fts5 unavailable'
                )
                """
            )

    def _fts_available(self) -> bool:
        row = self._connection.execute(
            "SELECT name FROM sqlite_master WHERE type = 'table' AND name = 'contacts_fts'"
        ).fetchone()
        return row is not None

    def _replace_fts_contact(self, contact: Contact) -> None:
        if not self._fts_available():
            return
        self._connection.execute("DELETE FROM contacts_fts WHERE contact_id = ?", (contact.id,))
        self._connection.execute(
            """
            INSERT INTO contacts_fts(
                contact_id, display_name, given_name, family_name, email, phone, organization, notes
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                contact.id,
                contact.display_name,
                contact.given_name or "",
                contact.family_name or "",
                contact.email or "",
                contact.phone or "",
                contact.organization or "",
                contact.notes or "",
            ),
        )

    def _delete_fts_contact(self, contact_id: int) -> None:
        if self._fts_available():
            self._connection.execute("DELETE FROM contacts_fts WHERE contact_id = ?", (contact_id,))

    def upsert_source_account(
        self, provider: str, account_uid: str, display_name: str | None = None
    ) -> SourceAccount:
        """Create or return a source account namespace."""
        now = _utc_now()
        with self._connection:
            self._connection.execute(
                """
                INSERT INTO source_accounts (provider, account_uid, display_name, created_at)
                VALUES (?, ?, ?, ?)
                ON CONFLICT(provider, account_uid) DO UPDATE SET
                    display_name = excluded.display_name
                """,
                (provider, account_uid, display_name, now),
            )
        row = self._connection.execute(
            """
            SELECT id, provider, account_uid, display_name
            FROM source_accounts
            WHERE provider = ? AND account_uid = ?
            """,
            (provider, account_uid),
        ).fetchone()
        return self._source_account_from_row(row)

    def insert_raw_record(
        self,
        *,
        source_account_id: int,
        source_record_id: str | None,
        format: str,
        payload: str,
    ) -> RawRecord:
        """Persist an unnormalized source payload before canonical contact creation."""
        content_hash = hashlib.sha256(payload.encode("utf-8")).hexdigest()
        now = _utc_now()
        with self._connection:
            cursor = self._connection.execute(
                """
                INSERT INTO raw_records (
                    source_account_id, source_record_id, format, payload, content_hash, imported_at
                ) VALUES (?, ?, ?, ?, ?, ?)
                """,
                (source_account_id, source_record_id, format, payload, content_hash, now),
            )
            if cursor.lastrowid is None:
                raise RuntimeError("raw record insert did not return an id")
            raw_record_id = cursor.lastrowid
            self._insert_audit_event(
                "raw_record.inserted",
                "raw_record",
                raw_record_id,
                "Raw source record stored before normalization.",
                {"format": format, "source_record_id": source_record_id},
            )
        return self.get_raw_record(raw_record_id)

    def quarantine_raw_record(self, raw_record_id: int, reason: str) -> RawRecord:
        """Mark a raw record as quarantined without deleting its payload."""
        with self._connection:
            self._connection.execute(
                """
                UPDATE raw_records
                SET quarantined_at = ?, quarantine_reason = ?
                WHERE id = ?
                """,
                (_utc_now(), reason, raw_record_id),
            )
            self._insert_audit_event(
                "raw_record.quarantined",
                "raw_record",
                raw_record_id,
                reason,
                {},
            )
        return self.get_raw_record(raw_record_id)

    def get_raw_record(self, raw_record_id: int) -> RawRecord:
        row = self._connection.execute(
            """
            SELECT id, source_account_id, source_record_id, format, payload, content_hash,
                   quarantine_reason
            FROM raw_records
            WHERE id = ?
            """,
            (raw_record_id,),
        ).fetchone()
        if row is None:
            raise KeyError(f"raw record not found: {raw_record_id}")
        return self._raw_record_from_row(row)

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
    ) -> Contact:
        """Create a canonical contact with optional provenance to a raw record."""
        clean_name = display_name.strip()
        if not clean_name:
            raise ValueError("display_name is required")
        now = _utc_now()
        with self._connection:
            cursor = self._connection.execute(
                """
                INSERT INTO contacts (
                    display_name, given_name, family_name, email, phone, organization, notes,
                    provenance_raw_record_id, created_at, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    clean_name,
                    _clean(given_name),
                    _clean(family_name),
                    _clean(email),
                    _clean(phone),
                    _clean(organization),
                    _clean(notes),
                    provenance_raw_record_id,
                    now,
                    now,
                ),
            )
            if cursor.lastrowid is None:
                raise RuntimeError("contact insert did not return an id")
            contact_id = cursor.lastrowid
            self._insert_audit_event(
                "contact.created",
                "contact",
                contact_id,
                "Contact created.",
                {"provenance_raw_record_id": provenance_raw_record_id},
            )
        contact = self.get_contact(contact_id)
        with self._connection:
            self._replace_fts_contact(contact)
        return contact

    def get_contact(self, contact_id: int) -> Contact:
        row = self._connection.execute(
            """
            SELECT id, display_name, given_name, family_name, email, phone, organization, notes,
                   provenance_raw_record_id
            FROM contacts
            WHERE id = ?
            """,
            (contact_id,),
        ).fetchone()
        if row is None:
            raise KeyError(f"contact not found: {contact_id}")
        return self._contact_from_row(row)

    def update_contact(self, contact_id: int, **fields: str | None) -> Contact:
        """Update supported contact fields."""
        allowed = {
            "display_name",
            "given_name",
            "family_name",
            "email",
            "phone",
            "organization",
            "notes",
        }
        unknown = set(fields) - allowed
        if unknown:
            names = ", ".join(sorted(unknown))
            raise ValueError(f"unsupported contact fields: {names}")
        if not fields:
            return self.get_contact(contact_id)
        if "display_name" in fields and not (fields["display_name"] or "").strip():
            raise ValueError("display_name is required")

        assignments = ", ".join(f"{field} = ?" for field in fields)
        values: list[object] = [_clean(value) for value in fields.values()]
        values.extend([_utc_now(), contact_id])
        with self._connection:
            self._connection.execute(
                f"UPDATE contacts SET {assignments}, updated_at = ? WHERE id = ?",
                values,
            )
            self._insert_audit_event(
                "contact.updated",
                "contact",
                contact_id,
                "Contact updated.",
                {"fields": sorted(fields)},
            )
        contact = self.get_contact(contact_id)
        with self._connection:
            self._replace_fts_contact(contact)
        return contact

    def delete_contact(self, contact_id: int) -> None:
        """Delete a local contact only; provider writes are intentionally absent."""
        with self._connection:
            self._delete_fts_contact(contact_id)
            self._connection.execute("DELETE FROM contacts WHERE id = ?", (contact_id,))
            self._insert_audit_event(
                "contact.deleted",
                "contact",
                contact_id,
                "Contact deleted locally.",
                {},
            )

    def list_contacts(self) -> list[Contact]:
        rows = self._connection.execute(
            """
            SELECT id, display_name, given_name, family_name, email, phone, organization, notes,
                   provenance_raw_record_id
            FROM contacts
            ORDER BY lower(display_name), id
            """
        ).fetchall()
        return [self._contact_from_row(row) for row in rows]

    def search_contacts(self, query: str) -> list[Contact]:
        """Search contacts with FTS5 when available, falling back to substring search."""
        cleaned = query.strip()
        if not cleaned:
            return []
        if self._fts_available():
            rows = self._connection.execute(
                """
                SELECT c.id, c.display_name, c.given_name, c.family_name, c.email, c.phone,
                       c.organization, c.notes, c.provenance_raw_record_id
                FROM contacts_fts f
                JOIN contacts c ON c.id = f.contact_id
                WHERE contacts_fts MATCH ?
                ORDER BY rank, lower(c.display_name), c.id
                """,
                (_fts_query(cleaned),),
            ).fetchall()
            return [self._contact_from_row(row) for row in rows]

        needle = f"%{cleaned.lower()}%"
        rows = self._connection.execute(
            """
            SELECT id, display_name, given_name, family_name, email, phone, organization, notes,
                   provenance_raw_record_id
            FROM contacts
            WHERE lower(display_name) LIKE ?
               OR lower(coalesce(given_name, '')) LIKE ?
               OR lower(coalesce(family_name, '')) LIKE ?
               OR lower(coalesce(email, '')) LIKE ?
               OR lower(coalesce(phone, '')) LIKE ?
               OR lower(coalesce(organization, '')) LIKE ?
               OR lower(coalesce(notes, '')) LIKE ?
            ORDER BY lower(display_name), id
            """,
            (needle, needle, needle, needle, needle, needle, needle),
        ).fetchall()
        return [self._contact_from_row(row) for row in rows]

    def record_audit_event(
        self,
        *,
        event_type: str,
        entity_type: str,
        entity_id: int | None,
        message: str,
        payload: dict[str, Any],
    ) -> None:
        """Append a local audit event for review workflows and safety gates."""
        with self._connection:
            self._insert_audit_event(event_type, entity_type, entity_id, message, payload)

    def audit_events(self) -> list[sqlite3.Row]:
        return list(
            self._connection.execute(
                """
                SELECT event_type, entity_type, entity_id, message, payload_json
                FROM audit_events
                ORDER BY id
                """
            )
        )

    def table_names(self) -> set[str]:
        rows = self._connection.execute(
            "SELECT name FROM sqlite_master WHERE type = 'table'"
        ).fetchall()
        return {str(row["name"]) for row in rows}

    def _insert_audit_event(
        self,
        event_type: str,
        entity_type: str,
        entity_id: int | None,
        message: str,
        payload: dict[str, Any],
    ) -> None:
        self._connection.execute(
            """
            INSERT INTO audit_events (
                event_type, entity_type, entity_id, message, payload_json, created_at
            ) VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                event_type,
                entity_type,
                entity_id,
                message,
                json.dumps(payload, sort_keys=True),
                _utc_now(),
            ),
        )

    @staticmethod
    def _source_account_from_row(row: sqlite3.Row) -> SourceAccount:
        return SourceAccount(
            id=int(row["id"]),
            provider=str(row["provider"]),
            account_uid=str(row["account_uid"]),
            display_name=row["display_name"],
        )

    @staticmethod
    def _raw_record_from_row(row: sqlite3.Row) -> RawRecord:
        return RawRecord(
            id=int(row["id"]),
            source_account_id=int(row["source_account_id"]),
            source_record_id=row["source_record_id"],
            format=str(row["format"]),
            payload=str(row["payload"]),
            content_hash=str(row["content_hash"]),
            quarantine_reason=row["quarantine_reason"],
        )

    @staticmethod
    def _contact_from_row(row: sqlite3.Row) -> Contact:
        return Contact(
            id=int(row["id"]),
            display_name=str(row["display_name"]),
            given_name=row["given_name"],
            family_name=row["family_name"],
            email=row["email"],
            phone=row["phone"],
            organization=row["organization"],
            notes=row["notes"],
            provenance_raw_record_id=row["provenance_raw_record_id"],
        )


def _clean(value: str | None) -> str | None:
    if value is None:
        return None
    stripped = value.strip()
    return stripped or None


def contacts_to_rows(contacts: Iterable[Contact]) -> list[dict[str, str]]:
    """Convert contacts to deterministic export dictionaries."""
    rows: list[dict[str, str]] = []
    for contact in contacts:
        rows.append(
            {
                "id": str(contact.id),
                "display_name": contact.display_name,
                "given_name": contact.given_name or "",
                "family_name": contact.family_name or "",
                "email": contact.email or "",
                "phone": contact.phone or "",
                "organization": contact.organization or "",
                "notes": contact.notes or "",
            }
        )
    return rows


def _fts_query(query: str) -> str:
    terms = [term.replace('"', '""') for term in query.split() if term]
    return " OR ".join(f'"{term}"*' for term in terms) or '""'
