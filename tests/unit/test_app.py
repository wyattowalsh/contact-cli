from __future__ import annotations

import json

from typer.testing import CliRunner

from contact_cli import __version__
from contact_cli.app import app

runner = CliRunner()


def test_version_command() -> None:
    result = runner.invoke(app, ["version"])

    assert result.exit_code == 0
    assert __version__ in result.stdout


def test_root_version_option() -> None:
    result = runner.invoke(app, ["--version"])

    assert result.exit_code == 0
    assert __version__ in result.stdout


def test_doctor_json_reports_safe_defaults(tmp_path) -> None:
    result = runner.invoke(app, ["doctor", "--json", "--base-dir", str(tmp_path)])

    assert result.exit_code == 0
    payload = json.loads(result.stdout)
    assert payload["provider_writes_enabled"] is False
    assert payload["browser_cookie_extraction_enabled"] is False
    assert payload["telemetry_enabled"] is False
    assert payload["config_dir"].endswith("config")


def test_init_creates_local_directories_without_provider_state(tmp_path) -> None:
    result = runner.invoke(app, ["init", "--json", "--base-dir", str(tmp_path)])

    assert result.exit_code == 0
    payload = json.loads(result.stdout)
    assert payload["provider_writes_enabled"] is False
    assert (tmp_path / "config").is_dir()
    assert (tmp_path / "data").is_dir()
    assert (tmp_path / "cache").is_dir()


def test_status_reports_provider_writes_disabled() -> None:
    result = runner.invoke(app, ["status", "--json"])

    assert result.exit_code == 0
    payload = json.loads(result.stdout)
    assert payload["provider_writes_enabled"] is False
    assert payload["browser_cookie_extraction_enabled"] is False
    assert payload["telemetry_enabled"] is False
