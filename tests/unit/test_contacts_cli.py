from __future__ import annotations

import json

from typer.testing import CliRunner

from contact_cli.app import app
from contact_cli.contacts import ContactService
from contact_cli.db import SQLModelContactStore
from contact_cli.domain import OperationStatus

runner = CliRunner()


def test_contact_service_add_list_search_and_summary(tmp_path) -> None:
    store = SQLModelContactStore(tmp_path / "contacts.sqlite3")
    store.initialize()
    service = ContactService(store)

    contact = service.add_contact(display_name="Ada Lovelace", email="ada@example.test")

    assert service.list_contacts() == [contact]
    assert service.search("lovelace") == [contact]
    summary = service.summarize()
    assert summary.status is OperationStatus.APPLIED
    assert summary.affected == 1


def test_contact_cli_add_list_and_search_are_local_only(tmp_path) -> None:
    add = runner.invoke(
        app,
        [
            "contact-add",
            "Grace Hopper",
            "--email",
            "grace@example.test",
            "--base-dir",
            str(tmp_path),
            "--json",
        ],
    )
    assert add.exit_code == 0
    add_payload = json.loads(add.stdout)
    assert add_payload["provider_writes_enabled"] is False
    assert add_payload["contact"]["display_name"] == "Grace Hopper"

    listed = runner.invoke(app, ["contacts", "--base-dir", str(tmp_path), "--json"])
    assert listed.exit_code == 0
    listed_payload = json.loads(listed.stdout)
    assert listed_payload["contacts"][0]["email"] == "grace@example.test"

    searched = runner.invoke(app, ["search", "hopper", "--base-dir", str(tmp_path), "--json"])
    assert searched.exit_code == 0
    search_payload = json.loads(searched.stdout)
    assert [item["display_name"] for item in search_payload["contacts"]] == ["Grace Hopper"]


def test_contact_cli_show_update_and_delete_are_local_only(tmp_path) -> None:
    add = runner.invoke(
        app,
        [
            "contact-add",
            "Katherine Johnson",
            "--email",
            "kj@example.test",
            "--base-dir",
            str(tmp_path),
            "--json",
        ],
    )
    contact_id = json.loads(add.stdout)["contact"]["id"]

    shown = runner.invoke(
        app, ["contact-show", str(contact_id), "--base-dir", str(tmp_path), "--json"]
    )
    assert shown.exit_code == 0
    assert json.loads(shown.stdout)["contact"]["display_name"] == "Katherine Johnson"

    updated = runner.invoke(
        app,
        [
            "contact-update",
            str(contact_id),
            "--notes",
            "NASA",
            "--base-dir",
            str(tmp_path),
            "--json",
        ],
    )
    assert updated.exit_code == 0
    assert json.loads(updated.stdout)["contact"]["notes"] == "NASA"

    planned = runner.invoke(
        app, ["contact-delete", str(contact_id), "--base-dir", str(tmp_path), "--json"]
    )
    assert planned.exit_code == 0
    planned_payload = json.loads(planned.stdout)
    assert planned_payload["result"]["status"] == "planned"

    executed = runner.invoke(
        app,
        ["contact-delete", str(contact_id), "--execute", "--base-dir", str(tmp_path), "--json"],
    )
    assert executed.exit_code == 0
    assert json.loads(executed.stdout)["result"]["status"] == "applied"
    assert (
        json.loads(runner.invoke(app, ["contacts", "--base-dir", str(tmp_path), "--json"]).stdout)[
            "contacts"
        ]
        == []
    )
