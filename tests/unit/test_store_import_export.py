from __future__ import annotations

import csv

import pytest

from contact_cli.db import ContactStore
from contact_cli.import_export import (
    export_contacts_csv,
    export_contacts_vcard,
    import_contacts_csv,
    import_contacts_vcard,
)


@pytest.fixture
def store(tmp_path):
    with ContactStore(tmp_path / "contacts.sqlite") as contact_store:
        contact_store.initialize()
        yield contact_store


def test_schema_contains_foundation_tables(store: ContactStore) -> None:
    assert {
        "source_accounts",
        "raw_records",
        "contacts",
        "audit_events",
        "outbox",
        "contacts_fts",
    }.issubset(store.table_names())


def test_contact_crud_and_search(store: ContactStore) -> None:
    contact = store.create_contact(
        display_name="Ada Lovelace",
        given_name="Ada",
        family_name="Lovelace",
        email="ada@example.test",
        phone="+44 20 0000 0000",
        organization="Analytical Engines",
    )

    assert store.get_contact(contact.id).email == "ada@example.test"
    assert store.search_contacts("analytical") == [contact]

    updated = store.update_contact(contact.id, notes="first programmer")
    assert updated.notes == "first programmer"
    assert store.search_contacts("programmer") == [updated]

    store.delete_contact(contact.id)
    with pytest.raises(KeyError):
        store.get_contact(contact.id)


def test_csv_import_stores_raw_before_contacts_and_quarantines_bad_rows(
    store: ContactStore, tmp_path
) -> None:
    account = store.upsert_source_account("file", "csv-import", "CSV Import")
    input_path = tmp_path / "contacts.csv"
    with input_path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(
            file,
            fieldnames=[
                "display_name",
                "given_name",
                "family_name",
                "email",
                "phone",
                "organization",
                "notes",
            ],
        )
        writer.writeheader()
        writer.writerow(
            {
                "display_name": "Grace Hopper",
                "given_name": "Grace",
                "family_name": "Hopper",
                "email": "grace@example.test",
                "phone": "",
                "organization": "Navy",
                "notes": "COBOL",
            }
        )
        writer.writerow(
            {
                "display_name": " ",
                "given_name": "",
                "family_name": "",
                "email": "",
                "phone": "",
                "organization": "",
                "notes": "no identity",
            }
        )

    result = import_contacts_csv(store, input_path, source_account_id=account.id)

    assert result.imported == 1
    assert result.quarantined == 1
    assert len(result.raw_record_ids) == 2
    contact = store.get_contact(result.contact_ids[0])
    assert contact.display_name == "Grace Hopper"
    assert contact.provenance_raw_record_id == result.raw_record_ids[0]
    assert store.get_raw_record(result.raw_record_ids[1]).quarantine_reason is not None

    events = [event["event_type"] for event in store.audit_events()]
    assert events.index("raw_record.inserted") < events.index("contact.created")
    assert "raw_record.quarantined" in events


def test_csv_export_round_trips_canonical_contacts(store: ContactStore, tmp_path) -> None:
    store.create_contact(display_name="Katherine Johnson", email="kj@example.test")
    output_path = tmp_path / "export.csv"

    export_contacts_csv(store, output_path)

    rows = list(csv.DictReader(output_path.open(newline="", encoding="utf-8")))
    assert rows == [
        {
            "id": "1",
            "display_name": "Katherine Johnson",
            "given_name": "",
            "family_name": "",
            "email": "kj@example.test",
            "phone": "",
            "organization": "",
            "notes": "",
        }
    ]


def test_vcard_import_export_preserves_raw_payload_and_quarantines_malformed(
    store: ContactStore, tmp_path
) -> None:
    account = store.upsert_source_account("file", "vcard-import", "vCard Import")
    input_path = tmp_path / "contacts.vcf"
    valid_card = "\n".join(
        [
            "BEGIN:VCARD",
            "VERSION:3.0",
            "FN:Alan Turing",
            "N:Turing;Alan;;;",
            "EMAIL:alan@example.test",
            "TEL:+44 1234",
            "END:VCARD",
        ]
    )
    malformed_card = "BEGIN:VCARD\nVERSION:3.0\nNOTE:no identity\nEND:VCARD"
    input_path.write_text(f"{valid_card}\n{malformed_card}\n", encoding="utf-8")

    result = import_contacts_vcard(store, input_path, source_account_id=account.id)

    assert result.imported == 1
    assert result.quarantined == 1
    raw = store.get_raw_record(result.raw_record_ids[0])
    assert raw.payload == valid_card
    contact = store.get_contact(result.contact_ids[0])
    assert contact.display_name == "Alan Turing"
    assert contact.given_name == "Alan"
    assert contact.family_name == "Turing"

    output_path = tmp_path / "export.vcf"
    export_contacts_vcard(store, output_path)
    exported = output_path.read_text(encoding="utf-8")
    assert "BEGIN:VCARD" in exported
    assert "FN:Alan Turing" in exported
    assert "EMAIL:alan@example.test" in exported
