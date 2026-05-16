from __future__ import annotations

import json
from pathlib import Path

from typer.testing import CliRunner

from contact_cli.app import app
from contact_cli.audit import run_assurance

ROOT = Path(__file__).resolve().parents[2]


def test_assurance_report_has_no_warnings_or_errors() -> None:
    report = run_assurance(ROOT)

    assert report.status == "passed"
    assert report.warnings == ()
    assert report.errors == ()
    assert report.passed is True
    assert "TASKGRAPH has no unresolved v1 state keys" in report.checks


def test_audit_assure_cli_exits_success_with_empty_warning_error_lists() -> None:
    result = CliRunner().invoke(app, ["audit-assure", "--repo-root", str(ROOT), "--json"])

    assert result.exit_code == 0, result.output
    payload = json.loads(result.output)
    assert payload["assurance"]["status"] == "passed"
    assert payload["assurance"]["warnings"] == []
    assert payload["assurance"]["errors"] == []
