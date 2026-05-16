"""CSV import/export for the local Contact CLI store."""

from __future__ import annotations

import csv
import json
from pathlib import Path
from typing import TextIO, cast

from contact_cli.domain import Contact, ImportResult, QuarantineRecord
from contact_cli.import_export.protocols import ContactImportExportStore

CSV_FIELDS = [
    "id",
    "display_name",
    "given_name",
    "family_name",
    "email",
    "phone",
    "organization",
    "notes",
]


def import_contacts_csv(
    store: ContactImportExportStore,
    path: str | Path,
    *,
    source_account_id: int,
) -> ImportResult:
    """Import contacts from CSV, storing every row as raw JSON before normalization."""
    imported = 0
    raw_record_ids: list[int] = []
    contact_ids: list[int] = []
    quarantine: list[QuarantineRecord] = []

    with Path(path).open(newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        if reader.fieldnames is None:
            return ImportResult(0, 0, (), (), ())
        for row_number, row in enumerate(reader, start=2):
            payload = json.dumps(row, sort_keys=True)
            raw = store.insert_raw_record(
                source_account_id=source_account_id,
                source_record_id=_source_record_id(row, row_number),
                format="csv",
                payload=payload,
            )
            raw_record_ids.append(raw.id)
            normalized = _normalize_row(row)
            if normalized is None:
                reason = "missing contact identity: expected a name, email, or phone"
                quarantined = store.quarantine_raw_record(raw.id, reason)
                quarantine.append(
                    QuarantineRecord(
                        raw_record_id=quarantined.id,
                        reason=reason,
                        payload=quarantined.payload,
                    )
                )
                continue
            contact = store.create_contact(
                **cast(dict[str, str], normalized),
                provenance_raw_record_id=raw.id,
            )
            imported += 1
            contact_ids.append(contact.id)

    return ImportResult(
        imported=imported,
        quarantined=len(quarantine),
        raw_record_ids=tuple(raw_record_ids),
        contact_ids=tuple(contact_ids),
        quarantine=tuple(quarantine),
    )


def export_contacts_csv(store: ContactImportExportStore, path: str | Path) -> None:
    """Export canonical contacts as deterministic UTF-8 CSV."""
    with Path(path).open("w", newline="", encoding="utf-8") as file:
        _write_contacts_csv(file, _contacts_to_rows(store.list_contacts()))


def _write_contacts_csv(file: TextIO, rows: list[dict[str, str]]) -> None:
    writer = csv.DictWriter(file, fieldnames=CSV_FIELDS, extrasaction="ignore")
    writer.writeheader()
    writer.writerows(rows)


def _source_record_id(row: dict[str, str | None], row_number: int) -> str:
    explicit_id = (row.get("id") or "").strip()
    return explicit_id or f"row:{row_number}"


def _normalize_row(row: dict[str, str | None]) -> dict[str, str | None] | None:
    given_name = _clean(row.get("given_name"))
    family_name = _clean(row.get("family_name"))
    email = _clean(row.get("email"))
    phone = _clean(row.get("phone"))
    display_name = _clean(row.get("display_name")) or _join_name(given_name, family_name)
    organization = _clean(row.get("organization"))
    notes = _clean(row.get("notes"))

    if display_name is None and email is None and phone is None:
        return None
    if display_name is None:
        display_name = email or phone
    return {
        "display_name": display_name,
        "given_name": given_name,
        "family_name": family_name,
        "email": email,
        "phone": phone,
        "organization": organization,
        "notes": notes,
    }


def _join_name(given_name: str | None, family_name: str | None) -> str | None:
    joined = " ".join(part for part in (given_name, family_name) if part)
    return joined or None


def _clean(value: str | None) -> str | None:
    if value is None:
        return None
    stripped = value.strip()
    return stripped or None


def _contacts_to_rows(contacts: list[Contact]) -> list[dict[str, str]]:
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
