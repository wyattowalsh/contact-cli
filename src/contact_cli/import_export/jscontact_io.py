"""JSContact-like JSON import/export preserving raw source payloads first.

The importer accepts either a single card object or a JSON array of card objects.  It intentionally
supports a conservative v1 shape rather than legacy migration aliases: display names, structured
names, emails, phones, organizations, and notes are normalized directly into the current canonical
projection.
"""

from __future__ import annotations

import json
from collections.abc import Mapping
from pathlib import Path
from typing import Any, cast

from contact_cli.domain import Contact, ImportResult, QuarantineRecord
from contact_cli.import_export.protocols import ContactImportExportStore

JsonObject = Mapping[str, Any]


def import_contacts_jscontact(
    store: ContactImportExportStore,
    path: str | Path,
    *,
    source_account_id: int,
) -> ImportResult:
    """Import JSContact-like JSON cards, storing each source object before normalization."""
    text = Path(path).read_text(encoding="utf-8")
    cards = _load_cards(text)
    imported = 0
    raw_record_ids: list[int] = []
    contact_ids: list[int] = []
    quarantine: list[QuarantineRecord] = []

    for index, card in enumerate(cards, start=1):
        payload = json.dumps(card, sort_keys=True, separators=(",", ":"))
        raw = store.insert_raw_record(
            source_account_id=source_account_id,
            source_record_id=str(card.get("uid") or card.get("id") or f"jscontact:{index}"),
            format="jscontact",
            payload=payload,
        )
        raw_record_ids.append(raw.id)
        normalized = _normalize_card(card)
        if normalized is None:
            reason = "missing JSContact identity: expected fullName/name, email, or phone"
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


def export_contacts_jscontact(store: ContactImportExportStore, path: str | Path) -> None:
    """Export canonical contacts as deterministic JSContact-like JSON."""
    payload = [_contact_to_card(contact) for contact in store.list_contacts()]
    Path(path).write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _load_cards(text: str) -> list[JsonObject]:
    loaded = json.loads(text)
    cards = loaded if isinstance(loaded, list) else [loaded]
    if not all(isinstance(card, dict) for card in cards):
        msg = "JSContact import expects an object or array of objects"
        raise ValueError(msg)
    return [cast(JsonObject, card) for card in cards]


def _normalize_card(card: JsonObject) -> dict[str, str | None] | None:
    name = card.get("name")
    name_map = name if isinstance(name, Mapping) else {}
    display_name = _clean(_string(card.get("fullName"))) or _join_name(
        _clean(_string(name_map.get("given"))), _clean(_string(name_map.get("surname")))
    )
    given_name = _clean(_string(name_map.get("given")))
    family_name = _clean(_string(name_map.get("surname")))
    email = _first_value(card.get("emails"))
    phone = _first_value(card.get("phones"))
    organization = _first_organization(card.get("organizations"))
    notes = _notes(card.get("notes"))
    if display_name is None and email is None and phone is None:
        return None
    return {
        "display_name": display_name or email or phone,
        "given_name": given_name,
        "family_name": family_name,
        "email": email,
        "phone": phone,
        "organization": organization,
        "notes": notes,
    }


def _contact_to_card(contact: Contact) -> dict[str, Any]:
    card: dict[str, Any] = {
        "@type": "Card",
        "uid": f"local:{contact.id}",
        "fullName": contact.display_name,
    }
    if contact.given_name or contact.family_name:
        card["name"] = {"given": contact.given_name or "", "surname": contact.family_name or ""}
    if contact.email:
        card["emails"] = {"primary": {"value": contact.email}}
    if contact.phone:
        card["phones"] = {"primary": {"value": contact.phone}}
    if contact.organization:
        card["organizations"] = {"primary": {"name": contact.organization}}
    if contact.notes:
        card["notes"] = {"primary": {"note": contact.notes}}
    return card


def _first_value(value: Any) -> str | None:
    if isinstance(value, Mapping):
        iterable = value.values()
    elif isinstance(value, list):
        iterable = value
    else:
        return None
    for item in iterable:
        if isinstance(item, str):
            cleaned = _clean(item)
        elif isinstance(item, Mapping):
            cleaned = _clean(_string(item.get("value")))
        else:
            cleaned = None
        if cleaned:
            return cleaned
    return None


def _first_organization(value: Any) -> str | None:
    if isinstance(value, Mapping):
        iterable = value.values()
    elif isinstance(value, list):
        iterable = value
    else:
        return None
    for item in iterable:
        if isinstance(item, str):
            cleaned = _clean(item)
        elif isinstance(item, Mapping):
            cleaned = _clean(_string(item.get("name")))
        else:
            cleaned = None
        if cleaned:
            return cleaned
    return None


def _notes(value: Any) -> str | None:
    if isinstance(value, str):
        return _clean(value)
    if isinstance(value, Mapping):
        notes = []
        for item in value.values():
            if isinstance(item, str):
                note = _clean(item)
            elif isinstance(item, Mapping):
                note = _clean(_string(item.get("note")))
            else:
                note = None
            if note:
                notes.append(note)
        return "\n".join(notes) or None
    return None


def _join_name(given_name: str | None, family_name: str | None) -> str | None:
    joined = " ".join(part for part in (given_name, family_name) if part)
    return joined or None


def _string(value: Any) -> str | None:
    return value if isinstance(value, str) else None


def _clean(value: str | None) -> str | None:
    if value is None:
        return None
    stripped = value.strip()
    return stripped or None
