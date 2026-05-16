"""SQLModel-backed persistence layer for Contact CLI.

This module mirrors the bootstrap SQLite repository with SQLModel table classes so future waves can
move toward SQLAlchemy/Alembic migrations without losing the raw-before-normalized invariant.
"""

from __future__ import annotations

import hashlib
import json
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from sqlalchemy import UniqueConstraint
from sqlmodel import Field, Session, SQLModel, create_engine, select

from contact_cli.domain import Contact, RawRecord, SourceAccount


def utc_now() -> str:
    """Return an ISO-8601 UTC timestamp suitable for SQLite text columns."""
    return datetime.now(UTC).isoformat(timespec="seconds")


class SourceAccountRow(SQLModel, table=True):
    """SQLModel table for local/provider source namespaces."""

    __tablename__ = "source_accounts"
    __table_args__ = (UniqueConstraint("provider", "account_uid"),)

    id: int | None = Field(default=None, primary_key=True)
    provider: str = Field(index=True)
    account_uid: str = Field(index=True)
    display_name: str | None = None
    created_at: str = Field(default_factory=utc_now)


class RawRecordRow(SQLModel, table=True):
    """SQLModel table for immutable source payloads stored before normalization."""

    __tablename__ = "raw_records"

    id: int | None = Field(default=None, primary_key=True)
    source_account_id: int = Field(foreign_key="source_accounts.id", index=True)
    source_record_id: str | None = Field(default=None, index=True)
    format: str = Field(index=True)
    payload: str
    content_hash: str = Field(index=True)
    imported_at: str = Field(default_factory=utc_now)
    quarantined_at: str | None = None
    quarantine_reason: str | None = None


class ContactRow(SQLModel, table=True):
    """SQLModel table for the canonical local contact projection."""

    __tablename__ = "contacts"

    id: int | None = Field(default=None, primary_key=True)
    display_name: str = Field(index=True)
    given_name: str | None = Field(default=None, index=True)
    family_name: str | None = Field(default=None, index=True)
    email: str | None = Field(default=None, index=True)
    phone: str | None = Field(default=None, index=True)
    organization: str | None = Field(default=None, index=True)
    notes: str | None = None
    provenance_raw_record_id: int | None = Field(default=None, foreign_key="raw_records.id")
    created_at: str = Field(default_factory=utc_now)
    updated_at: str = Field(default_factory=utc_now)


class AuditEventRow(SQLModel, table=True):
    """SQLModel table for append-only local audit events."""

    __tablename__ = "audit_events"

    id: int | None = Field(default=None, primary_key=True)
    event_type: str = Field(index=True)
    entity_type: str = Field(index=True)
    entity_id: int | None = Field(default=None, index=True)
    message: str
    payload_json: str = "{}"
    created_at: str = Field(default_factory=utc_now)


class OutboxRow(SQLModel, table=True):
    """SQLModel table for future provider writes, persisted as disabled dry-run work."""

    __tablename__ = "outbox"

    id: int | None = Field(default=None, primary_key=True)
    operation: str = Field(index=True)
    entity_type: str = Field(index=True)
    entity_id: int | None = Field(default=None, index=True)
    payload_json: str
    status: str = Field(default="pending", index=True)
    dry_run: bool = True
    created_at: str = Field(default_factory=utc_now)


class SQLModelContactStore:
    """Production-oriented SQLModel repository with explicit short sessions."""

    def __init__(self, database_path: str | Path, *, echo: bool = False) -> None:
        self.database_path = Path(database_path)
        self.database_path.parent.mkdir(parents=True, exist_ok=True)
        self.engine = create_engine(f"sqlite:///{self.database_path}", echo=echo)

    def initialize(self) -> None:
        """Create SQLModel tables registered in this module."""
        SQLModel.metadata.create_all(self.engine)

    def upsert_source_account(
        self, provider: str, account_uid: str, display_name: str | None = None
    ) -> SourceAccount:
        """Create or update a source account and return its domain object."""
        with Session(self.engine) as session:
            statement = select(SourceAccountRow).where(
                SourceAccountRow.provider == provider,
                SourceAccountRow.account_uid == account_uid,
            )
            row = session.exec(statement).one_or_none()
            if row is None:
                row = SourceAccountRow(
                    provider=provider,
                    account_uid=account_uid,
                    display_name=display_name,
                )
                session.add(row)
            else:
                row.display_name = display_name
            session.commit()
            session.refresh(row)
            return _source_account_from_row(row)

    def insert_raw_record(
        self,
        *,
        source_account_id: int,
        source_record_id: str | None,
        format: str,
        payload: str,
    ) -> RawRecord:
        """Persist a raw source payload before any normalization or canonical merge."""
        content_hash = hashlib.sha256(payload.encode("utf-8")).hexdigest()
        with Session(self.engine) as session:
            row = RawRecordRow(
                source_account_id=source_account_id,
                source_record_id=source_record_id,
                format=format,
                payload=payload,
                content_hash=content_hash,
            )
            session.add(row)
            session.commit()
            session.refresh(row)
            raw = _raw_record_from_row(row)
            self._insert_audit_event(
                session,
                "raw_record.inserted",
                "raw_record",
                raw.id,
                "Raw source record stored before normalization.",
                {"format": format, "source_record_id": source_record_id},
            )
            session.commit()
            return raw

    def quarantine_raw_record(self, raw_record_id: int, reason: str) -> RawRecord:
        """Mark a raw record as quarantined while preserving its original payload."""
        with Session(self.engine) as session:
            row = session.get(RawRecordRow, raw_record_id)
            if row is None:
                raise KeyError(f"raw record not found: {raw_record_id}")
            row.quarantined_at = utc_now()
            row.quarantine_reason = reason
            self._insert_audit_event(
                session,
                "raw_record.quarantined",
                "raw_record",
                raw_record_id,
                reason,
                {},
            )
            session.add(row)
            session.commit()
            session.refresh(row)
            return _raw_record_from_row(row)

    def get_raw_record(self, raw_record_id: int) -> RawRecord:
        """Return a raw record by id."""
        with Session(self.engine) as session:
            row = session.get(RawRecordRow, raw_record_id)
            if row is None:
                raise KeyError(f"raw record not found: {raw_record_id}")
            return _raw_record_from_row(row)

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
        """Create a canonical contact with optional field provenance to a raw record."""
        clean_name = _clean_required(display_name, "display_name")
        now = utc_now()
        with Session(self.engine) as session:
            row = ContactRow(
                display_name=clean_name,
                given_name=_clean(given_name),
                family_name=_clean(family_name),
                email=_clean(email),
                phone=_clean(phone),
                organization=_clean(organization),
                notes=_clean(notes),
                provenance_raw_record_id=provenance_raw_record_id,
                created_at=now,
                updated_at=now,
            )
            session.add(row)
            session.commit()
            session.refresh(row)
            contact = _contact_from_row(row)
            self._insert_audit_event(
                session,
                "contact.created",
                "contact",
                contact.id,
                "Contact created.",
                {"provenance_raw_record_id": provenance_raw_record_id},
            )
            session.commit()
            return contact

    def get_contact(self, contact_id: int) -> Contact:
        """Return a contact by id."""
        with Session(self.engine) as session:
            row = session.get(ContactRow, contact_id)
            if row is None:
                raise KeyError(f"contact not found: {contact_id}")
            return _contact_from_row(row)

    def update_contact(self, contact_id: int, **fields: str | None) -> Contact:
        """Update a local contact and append an audit event."""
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
            raise ValueError(f"unsupported contact fields: {', '.join(sorted(unknown))}")
        if not fields:
            return self.get_contact(contact_id)
        if "display_name" in fields:
            fields["display_name"] = _clean_required(fields["display_name"] or "", "display_name")

        with Session(self.engine) as session:
            row = session.get(ContactRow, contact_id)
            if row is None:
                raise KeyError(f"contact not found: {contact_id}")
            for key, value in fields.items():
                setattr(row, key, _clean(value))
            row.updated_at = utc_now()
            session.add(row)
            self._insert_audit_event(
                session,
                "contact.updated",
                "contact",
                contact_id,
                "Contact updated locally.",
                {"fields": sorted(fields)},
            )
            session.commit()
            session.refresh(row)
            return _contact_from_row(row)

    def delete_contact(self, contact_id: int, *, dry_run: bool = True) -> bool:
        """Delete a local contact only when dry_run is false."""
        with Session(self.engine) as session:
            row = session.get(ContactRow, contact_id)
            if row is None:
                raise KeyError(f"contact not found: {contact_id}")
            if dry_run:
                self._insert_audit_event(
                    session,
                    "contact.delete_planned",
                    "contact",
                    contact_id,
                    "Dry-run local contact delete planned.",
                    {},
                )
                session.commit()
                return False
            session.delete(row)
            self._insert_audit_event(
                session,
                "contact.deleted",
                "contact",
                contact_id,
                "Contact deleted locally.",
                {},
            )
            session.commit()
            return True

    def list_contacts(self) -> list[Contact]:
        """Return contacts ordered by display name."""
        with Session(self.engine) as session:
            rows = session.exec(select(ContactRow)).all()
            return [
                _contact_from_row(row)
                for row in sorted(
                    rows, key=lambda item: (item.display_name.casefold(), item.id or 0)
                )
            ]

    def search_contacts(self, query: str) -> list[Contact]:
        """Case-insensitive SQLModel search fallback for services not requiring FTS ranking."""
        cleaned = query.casefold().strip()
        if not cleaned:
            return []
        return [
            contact
            for contact in self.list_contacts()
            if cleaned
            in " ".join(
                part or ""
                for part in (
                    contact.display_name,
                    contact.given_name,
                    contact.family_name,
                    contact.email,
                    contact.phone,
                    contact.organization,
                    contact.notes,
                )
            ).casefold()
        ]

    def add_outbox_dry_run(
        self,
        *,
        operation: str,
        entity_type: str,
        entity_id: int | None,
        payload: dict[str, Any],
    ) -> int:
        """Persist a dry-run outbox item without enabling provider writes."""
        with Session(self.engine) as session:
            row = OutboxRow(
                operation=operation,
                entity_type=entity_type,
                entity_id=entity_id,
                payload_json=json.dumps(payload, sort_keys=True),
                dry_run=True,
            )
            session.add(row)
            session.commit()
            session.refresh(row)
            if row.id is None:
                raise RuntimeError("outbox insert did not return an id")
            return row.id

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
        with Session(self.engine) as session:
            self._insert_audit_event(session, event_type, entity_type, entity_id, message, payload)
            session.commit()

    def audit_events(self) -> list[AuditEventRow]:
        """Return audit rows in insertion order."""
        with Session(self.engine) as session:
            rows = session.exec(select(AuditEventRow)).all()
            return sorted(rows, key=lambda item: item.id or 0)

    @staticmethod
    def _insert_audit_event(
        session: Session,
        event_type: str,
        entity_type: str,
        entity_id: int | None,
        message: str,
        payload: dict[str, Any],
    ) -> None:
        session.add(
            AuditEventRow(
                event_type=event_type,
                entity_type=entity_type,
                entity_id=entity_id,
                message=message,
                payload_json=json.dumps(payload, sort_keys=True),
            )
        )


def _source_account_from_row(row: SourceAccountRow) -> SourceAccount:
    if row.id is None:
        raise RuntimeError("source account row is missing id")
    return SourceAccount(
        id=row.id,
        provider=row.provider,
        account_uid=row.account_uid,
        display_name=row.display_name,
    )


def _raw_record_from_row(row: RawRecordRow) -> RawRecord:
    if row.id is None:
        raise RuntimeError("raw record row is missing id")
    return RawRecord(
        id=row.id,
        source_account_id=row.source_account_id,
        source_record_id=row.source_record_id,
        format=row.format,
        payload=row.payload,
        content_hash=row.content_hash,
        quarantine_reason=row.quarantine_reason,
    )


def _contact_from_row(row: ContactRow) -> Contact:
    if row.id is None:
        raise RuntimeError("contact row is missing id")
    return Contact(
        id=row.id,
        display_name=row.display_name,
        given_name=row.given_name,
        family_name=row.family_name,
        email=row.email,
        phone=row.phone,
        organization=row.organization,
        notes=row.notes,
        provenance_raw_record_id=row.provenance_raw_record_id,
    )


def _clean(value: str | None) -> str | None:
    if value is None:
        return None
    stripped = value.strip()
    return stripped or None


def _clean_required(value: str, field_name: str) -> str:
    stripped = value.strip()
    if not stripped:
        raise ValueError(f"{field_name} is required")
    return stripped
