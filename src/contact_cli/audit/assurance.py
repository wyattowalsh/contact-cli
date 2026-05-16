"""Repository assurance checks for the completed v1 wave set."""

from __future__ import annotations

import tomllib
from dataclasses import dataclass
from pathlib import Path

from contact_cli.security.cookies import assert_no_cookie_dependencies

REQUIRED_COMMANDS = frozenset(
    {
        "version",
        "doctor",
        "init",
        "status",
        "contact-add",
        "contact-show",
        "contact-update",
        "contact-delete",
        "contacts",
        "search",
        "import-csv",
        "import-vcard",
        "import-jscontact",
        "export-csv",
        "export-vcard",
        "export-jscontact",
        "dedupe-candidates",
        "dedupe-merge-preview",
        "dedupe-review",
        "provider-fixture-pull",
        "sync-plan-fixture",
        "audit-assure",
    }
)

REQUIRED_TASKGRAPH_MARKERS = frozenset(
    {
        "implementation_maturity: v1-complete-assured-local-first-fixture-sync-review",
        "live_provider_sync: blocked",
        "provider_writes: disabled",
        "status: completed_with_cli_review",
        "status: safety_gate_complete_writes_disabled",
        "status: completed_constraints_only",
        "assurance_status: passed",
        "audit_warnings: []",
    }
)

FORBIDDEN_TEXT_MARKERS = frozenset(
    {
        "browser-cookie3",
        "pycookiecheat",
        "rookiepy",
        "cookies-from-browser",
    }
)


@dataclass(frozen=True, slots=True)
class AssuranceReport:
    """Machine-readable assurance report for local v1 release checks."""

    status: str
    checks: tuple[str, ...]
    warnings: tuple[str, ...]
    errors: tuple[str, ...]

    @property
    def passed(self) -> bool:
        """Return True when all assurance checks completed without warnings or errors."""
        return self.status == "passed" and not self.warnings and not self.errors


def run_assurance(repo_root: str | Path) -> AssuranceReport:
    """Run deterministic no-network assurance checks for the v1 wave set."""
    root = Path(repo_root)
    checks: list[str] = []
    warnings: list[str] = []
    errors: list[str] = []

    _check_pyproject(root, checks, errors)
    _check_command_surface(checks, errors)
    _check_taskgraph(root, checks, errors)
    _check_docs_site(root, checks, errors)
    _check_forbidden_text(root, checks, errors)

    status = "passed" if not warnings and not errors else "failed"
    return AssuranceReport(
        status=status,
        checks=tuple(checks),
        warnings=tuple(warnings),
        errors=tuple(errors),
    )


def _check_pyproject(root: Path, checks: list[str], errors: list[str]) -> None:
    pyproject = root / "pyproject.toml"
    if not pyproject.is_file():
        errors.append("pyproject.toml is missing")
        return
    data = tomllib.loads(pyproject.read_text(encoding="utf-8"))
    project = data.get("project", {})
    dependencies = list(project.get("dependencies", []))
    dependency_groups = data.get("dependency-groups", {})
    for group in dependency_groups.values():
        dependencies.extend(group)
    try:
        assert_no_cookie_dependencies(dependencies)
    except ValueError as exc:
        errors.append(str(exc))
    else:
        checks.append("pyproject has no browser-cookie extraction dependencies")
    if project.get("requires-python") != ">=3.13":
        errors.append("pyproject must require Python >=3.13")
    else:
        checks.append("pyproject requires Python >=3.13")


def _check_command_surface(checks: list[str], errors: list[str]) -> None:
    from contact_cli.app import command_names

    missing = sorted(REQUIRED_COMMANDS - command_names())
    if missing:
        errors.append("missing CLI commands: " + ", ".join(missing))
        return
    checks.append("CLI exposes the complete v1 command surface")


def _check_taskgraph(root: Path, checks: list[str], errors: list[str]) -> None:
    taskgraph = root / "TASKGRAPH.yaml"
    if not taskgraph.is_file():
        errors.append("TASKGRAPH.yaml is missing")
        return
    text = taskgraph.read_text(encoding="utf-8")
    missing = sorted(marker for marker in REQUIRED_TASKGRAPH_MARKERS if marker not in text)
    if missing:
        errors.append("TASKGRAPH.yaml missing markers: " + "; ".join(missing))
    else:
        checks.append("TASKGRAPH records completed v1 assurance markers")
    forbidden_state_keys = (
        "remaining:",
        "deferred:",
        "blocked_or_deferred:",
        "blocked_until_future_task:",
    )
    present = sorted(key for key in forbidden_state_keys if key in text)
    if present:
        errors.append("TASKGRAPH contains unresolved state keys: " + ", ".join(present))
    else:
        checks.append("TASKGRAPH has no unresolved v1 state keys")


def _check_docs_site(root: Path, checks: list[str], errors: list[str]) -> None:
    docs_site = root / "docs-site"
    forbidden_scaffold = (
        "package.json",
        "next.config.js",
        "next.config.mjs",
        "source.config.ts",
        "app/layout.tsx",
        "app/page.tsx",
    )
    present = [path for path in forbidden_scaffold if (docs_site / path).exists()]
    if present:
        errors.append("docs-site contains scaffold files: " + ", ".join(present))
    else:
        checks.append("docs-site remains constraints-only")


def _check_forbidden_text(root: Path, checks: list[str], errors: list[str]) -> None:
    searched_files = [root / "pyproject.toml", root / "uv.lock"]
    combined = "\n".join(
        path.read_text(encoding="utf-8", errors="replace").casefold()
        for path in searched_files
        if path.exists()
    )
    found = sorted(marker for marker in FORBIDDEN_TEXT_MARKERS if marker in combined)
    if found:
        errors.append("forbidden cookie extraction dependency text found: " + ", ".join(found))
    else:
        checks.append("lock/config text has no forbidden cookie extraction dependency names")
