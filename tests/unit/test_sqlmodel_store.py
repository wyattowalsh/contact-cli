from __future__ import annotations

import json

import pytest
from sqlmodel import Session, select

from contact_cli.db.sqlmodel_store import (
    ContactRow,
    OutboxRow,
    RawRecordRow,
    SourceAccountRow,
    SQLModelContactStore,
)


def test_sqlmodel_store_creates_schema_and_preserves_raw_before_contact(tmp_path) -> None:
    store = SQLModelContactStore(tmp_path / "sqlmodel.sqlite3")
    store.initialize()

    account = store.upsert_source_account("csv", "import-1", "CSV Import")
    raw = store.insert_raw_record(
        source_account_id=account.id,
        source_record_id="row:2",
        format="csv",
        payload=json.dumps({"display_name": "Ada Lovelace"}),
    )
    contact = store.create_contact(
        display_name="Ada Lovelace",
        email="ada@example.test",
        provenance_raw_record_id=raw.id,
    )

    assert store.get_raw_record(raw.id).payload == raw.payload
    assert store.get_contact(contact.id).provenance_raw_record_id == raw.id
    assert store.search_contacts("lovelace") == [contact]
    assert [event.event_type for event in store.audit_events()] == [
        "raw_record.inserted",
        "contact.created",
    ]

    with Session(store.engine) as session:
        assert session.exec(select(SourceAccountRow)).one().provider == "csv"
        assert session.exec(select(RawRecordRow)).one().content_hash == raw.content_hash
        assert session.exec(select(ContactRow)).one().display_name == "Ada Lovelace"


def test_sqlmodel_store_quarantine_and_dry_run_outbox(tmp_path) -> None:
    store = SQLModelContactStore(tmp_path / "sqlmodel.sqlite3")
    store.initialize()
    account = store.upsert_source_account("vcard", "import-1", "vCard Import")
    raw = store.insert_raw_record(
        source_account_id=account.id,
        source_record_id="card:1",
        format="vcard",
        payload="BEGIN:VCARD\nEND:VCARD",
    )

    quarantined = store.quarantine_raw_record(raw.id, "missing identity")
    outbox_id = store.add_outbox_dry_run(
        operation="update",
        entity_type="contact",
        entity_id=None,
        payload={"reason": "fixture only"},
    )

    assert quarantined.quarantine_reason == "missing identity"
    with Session(store.engine) as session:
        outbox = session.get(OutboxRow, outbox_id)
        assert outbox is not None
        assert outbox.dry_run is True
        assert outbox.status == "pending"


def test_sqlmodel_store_rejects_empty_contact_names(tmp_path) -> None:
    store = SQLModelContactStore(tmp_path / "sqlmodel.sqlite3")
    store.initialize()

    with pytest.raises(ValueError, match="display_name is required"):
        store.create_contact(display_name="  ")
