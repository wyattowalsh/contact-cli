from __future__ import annotations

import csv
import json

from typer.testing import CliRunner

from contact_cli.app import app

runner = CliRunner()


def test_csv_import_export_cli_preserves_raw_and_exports_contacts(tmp_path) -> None:
    csv_path = tmp_path / "input.csv"
    with csv_path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=["display_name", "email", "phone"])
        writer.writeheader()
        writer.writerow({"display_name": "Ada Lovelace", "email": "ada@example.test", "phone": ""})
        writer.writerow({"display_name": "", "email": "", "phone": ""})

    imported = runner.invoke(
        app, ["import-csv", str(csv_path), "--base-dir", str(tmp_path), "--json"]
    )
    assert imported.exit_code == 0
    payload = json.loads(imported.stdout)
    assert payload["provider_writes_enabled"] is False
    assert payload["import"]["imported"] == 1
    assert payload["import"]["quarantined"] == 1
    assert len(payload["import"]["raw_record_ids"]) == 2

    output = tmp_path / "out.csv"
    exported = runner.invoke(
        app, ["export-csv", str(output), "--base-dir", str(tmp_path), "--json"]
    )
    assert exported.exit_code == 0
    assert json.loads(exported.stdout)["exported"] == 1
    rows = list(csv.DictReader(output.open(newline="", encoding="utf-8")))
    assert rows[0]["display_name"] == "Ada Lovelace"


def test_vcard_import_export_cli(tmp_path) -> None:
    vcard = tmp_path / "input.vcf"
    vcard.write_text(
        "BEGIN:VCARD\nVERSION:3.0\nFN:Grace Hopper\nEMAIL:grace@example.test\nEND:VCARD\n",
        encoding="utf-8",
    )

    imported = runner.invoke(
        app, ["import-vcard", str(vcard), "--base-dir", str(tmp_path), "--json"]
    )
    assert imported.exit_code == 0
    assert json.loads(imported.stdout)["import"]["imported"] == 1

    output = tmp_path / "out.vcf"
    exported = runner.invoke(
        app, ["export-vcard", str(output), "--base-dir", str(tmp_path), "--json"]
    )
    assert exported.exit_code == 0
    assert "FN:Grace Hopper" in output.read_text(encoding="utf-8")
