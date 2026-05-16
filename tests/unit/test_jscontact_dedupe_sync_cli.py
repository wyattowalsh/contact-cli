from __future__ import annotations

import json
from pathlib import Path

from typer.testing import CliRunner

from contact_cli.app import app, command_names

FIXTURES = Path(__file__).parents[1] / "fixtures" / "providers"


def test_jscontact_import_export_preserves_raw_first(tmp_path: Path) -> None:
    runner = CliRunner()
    base_dir = tmp_path / "home"
    source = tmp_path / "contacts.json"
    target = tmp_path / "export.json"
    source.write_text(
        json.dumps(
            [
                {
                    "@type": "Card",
                    "uid": "card-1",
                    "fullName": "Ada Lovelace",
                    "name": {"given": "Ada", "surname": "Lovelace"},
                    "emails": {"primary": {"value": "ada@example.test"}},
                    "phones": {"primary": {"value": "+1 555 0100"}},
                    "organizations": {"primary": {"name": "Analytical Engines"}},
                },
                {"uid": "bad-card"},
            ]
        ),
        encoding="utf-8",
    )

    imported = runner.invoke(
        app, ["import-jscontact", str(source), "--base-dir", str(base_dir), "--json"]
    )
    assert imported.exit_code == 0, imported.output
    payload = json.loads(imported.output)
    assert payload["import"]["imported"] == 1
    assert payload["import"]["quarantined"] == 1
    assert len(payload["import"]["raw_record_ids"]) == 2

    exported = runner.invoke(
        app, ["export-jscontact", str(target), "--base-dir", str(base_dir), "--json"]
    )
    assert exported.exit_code == 0, exported.output
    cards = json.loads(target.read_text(encoding="utf-8"))
    assert cards == [
        {
            "@type": "Card",
            "emails": {"primary": {"value": "ada@example.test"}},
            "fullName": "Ada Lovelace",
            "name": {"given": "Ada", "surname": "Lovelace"},
            "organizations": {"primary": {"name": "Analytical Engines"}},
            "phones": {"primary": {"value": "+1 555 0100"}},
            "uid": "local:1",
        }
    ]


def test_dedupe_review_cli_records_decision_without_merge(tmp_path: Path) -> None:
    runner = CliRunner()
    base_dir = tmp_path / "home"
    runner.invoke(
        app,
        ["contact-add", "Ada Lovelace", "--email", "ada@example.test", "--base-dir", str(base_dir)],
    )
    runner.invoke(
        app,
        ["contact-add", "A. Lovelace", "--email", "ada@example.test", "--base-dir", str(base_dir)],
    )

    candidates = runner.invoke(app, ["dedupe-candidates", "--base-dir", str(base_dir), "--json"])
    assert candidates.exit_code == 0, candidates.output
    candidate_payload = json.loads(candidates.output)
    assert candidate_payload["candidates"][0]["recommendation"] == "needs_review"

    review = runner.invoke(
        app,
        [
            "dedupe-review",
            "1",
            "2",
            "--decision",
            "merge",
            "--reviewer",
            "unit-test",
            "--base-dir",
            str(base_dir),
            "--json",
        ],
    )
    assert review.exit_code == 0, review.output
    review_payload = json.loads(review.output)
    assert review_payload["review"]["decision"] == "merge"

    contacts = runner.invoke(app, ["contacts", "--base-dir", str(base_dir), "--json"])
    assert contacts.exit_code == 0, contacts.output
    assert len(json.loads(contacts.output)["contacts"]) == 2


def test_provider_fixture_pull_and_dry_run_sync_plan_cli() -> None:
    runner = CliRunner()
    fixture = FIXTURES / "google_people.json"

    pulled = runner.invoke(app, ["provider-fixture-pull", "google", str(fixture), "--json"])
    assert pulled.exit_code == 0, pulled.output
    pull_payload = json.loads(pulled.output)
    assert pull_payload["stored_records"] == 1
    assert pull_payload["provider_writes_enabled"] is False

    planned = runner.invoke(
        app,
        [
            "sync-plan-fixture",
            "google",
            str(fixture),
            "--outbound-update",
            "1",
            "--json",
        ],
    )
    assert planned.exit_code == 0, planned.output
    plan_payload = json.loads(planned.output)["sync_plan"]
    assert plan_payload["dry_run"] is True
    assert plan_payload["outbound_updates"] == 1
    assert plan_payload["requires_confirmation"] is True


def test_new_wave_commands_are_documented_for_docs_constraints() -> None:
    assert {
        "import-jscontact",
        "export-jscontact",
        "dedupe-candidates",
        "dedupe-merge-preview",
        "dedupe-review",
        "provider-fixture-pull",
        "sync-plan-fixture",
    } <= command_names()
