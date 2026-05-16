"""Minimal vCard import/export preserving original payloads."""

from __future__ import annotations

from pathlib import Path
from typing import cast

from contact_cli.domain import Contact, ImportResult, QuarantineRecord
from contact_cli.import_export.protocols import ContactImportExportStore


def import_contacts_vcard(
    store: ContactImportExportStore,
    path: str | Path,
    *,
    source_account_id: int,
) -> ImportResult:
    """Import vCards using a conservative parser and quarantine malformed cards."""
    text = Path(path).read_text(encoding="utf-8")
    imported = 0
    raw_record_ids: list[int] = []
    contact_ids: list[int] = []
    quarantine: list[QuarantineRecord] = []

    for index, card in enumerate(_split_cards(text), start=1):
        raw = store.insert_raw_record(
            source_account_id=source_account_id,
            source_record_id=f"vcard:{index}",
            format="vcard",
            payload=card,
        )
        raw_record_ids.append(raw.id)
        normalized = _normalize_card(card)
        if normalized is None:
            reason = "malformed vCard: expected BEGIN/END and a name, email, or phone"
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
        imported, len(quarantine), tuple(raw_record_ids), tuple(contact_ids), tuple(quarantine)
    )


def export_contacts_vcard(store: ContactImportExportStore, path: str | Path) -> None:
    """Export canonical contacts as simple vCard 3.0 records."""
    content = "\n".join(_contact_to_vcard(contact) for contact in store.list_contacts())
    if content:
        content += "\n"
    Path(path).write_text(content, encoding="utf-8")


def _split_cards(text: str) -> list[str]:
    cards: list[str] = []
    current: list[str] = []
    for line in text.splitlines():
        if line.upper() == "BEGIN:VCARD" and current:
            cards.append("\n".join(current))
            current = []
        current.append(line)
        if line.upper() == "END:VCARD":
            cards.append("\n".join(current))
            current = []
    if current:
        cards.append("\n".join(current))
    return [card for card in cards if card.strip()]


def _normalize_card(card: str) -> dict[str, str | None] | None:
    lines = [line.strip() for line in card.splitlines() if line.strip()]
    if not lines or lines[0].upper() != "BEGIN:VCARD" or lines[-1].upper() != "END:VCARD":
        return None

    values: dict[str, str] = {}
    given_name: str | None = None
    family_name: str | None = None
    for line in lines[1:-1]:
        if ":" not in line:
            continue
        name, value = line.split(":", 1)
        key = name.split(";", 1)[0].upper()
        clean_value = _unescape(value.strip())
        if key == "FN":
            values["display_name"] = clean_value
        elif key == "N":
            family_name, given_name = _parse_structured_name(clean_value)
        elif key == "EMAIL" and "email" not in values:
            values["email"] = clean_value
        elif key == "TEL" and "phone" not in values:
            values["phone"] = clean_value
        elif key == "ORG":
            values["organization"] = clean_value
        elif key == "NOTE":
            values["notes"] = clean_value

    display_name = _clean(values.get("display_name")) or _join_name(given_name, family_name)
    email = _clean(values.get("email"))
    phone = _clean(values.get("phone"))
    if display_name is None and email is None and phone is None:
        return None
    return {
        "display_name": display_name or email or phone,
        "given_name": given_name,
        "family_name": family_name,
        "email": email,
        "phone": phone,
        "organization": _clean(values.get("organization")),
        "notes": _clean(values.get("notes")),
    }


def _contact_to_vcard(contact: Contact) -> str:
    lines = [
        "BEGIN:VCARD",
        "VERSION:3.0",
        f"FN:{_escape(contact.display_name)}",
        f"N:{_escape(contact.family_name or '')};{_escape(contact.given_name or '')};;;",
    ]
    if contact.email:
        lines.append(f"EMAIL:{_escape(contact.email)}")
    if contact.phone:
        lines.append(f"TEL:{_escape(contact.phone)}")
    if contact.organization:
        lines.append(f"ORG:{_escape(contact.organization)}")
    if contact.notes:
        lines.append(f"NOTE:{_escape(contact.notes)}")
    lines.append("END:VCARD")
    return "\n".join(lines)


def _parse_structured_name(value: str) -> tuple[str | None, str | None]:
    parts = value.split(";")
    family_name = _clean(parts[0]) if parts else None
    given_name = _clean(parts[1]) if len(parts) > 1 else None
    return family_name, given_name


def _join_name(given_name: str | None, family_name: str | None) -> str | None:
    joined = " ".join(part for part in (given_name, family_name) if part)
    return joined or None


def _escape(value: str) -> str:
    return value.replace("\\", "\\\\").replace(";", "\\;").replace(",", "\\,").replace("\n", "\\n")


def _unescape(value: str) -> str:
    return value.replace("\\n", "\n").replace("\\,", ",").replace("\\;", ";").replace("\\\\", "\\")


def _clean(value: str | None) -> str | None:
    if value is None:
        return None
    stripped = value.strip()
    return stripped or None
