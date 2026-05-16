from __future__ import annotations

from pathlib import Path

from contact_cli.app import command_names

ROOT = Path(__file__).resolve().parents[2]
DOCS_SITE = ROOT / "docs-site"
CONSTRAINT_FILES = (
    "README.md",
    "fumadocs-feature-inventory.md",
    "fumadocs-implementation-checklist.md",
    "routes-and-layouts.md",
    "mdx-components-and-patterns.md",
    "export-and-distribution.md",
)


def _read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def _cli_subcommands() -> set[str]:
    return command_names()


def _readme_command_names() -> set[str]:
    readme = _read(ROOT / "README.md")
    return {
        command
        for command in (
            "version",
            "doctor",
            "init",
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
            "audit-assure",
        )
        if f"ct {command}" in readme
    }


def test_docs_site_is_constraints_only_without_app_scaffold() -> None:
    for filename in CONSTRAINT_FILES:
        assert (DOCS_SITE / filename).is_file(), filename

    forbidden_scaffold = (
        "package.json",
        "next.config.js",
        "next.config.mjs",
        "source.config.ts",
        "app/layout.tsx",
        "app/page.tsx",
    )
    for relative_path in forbidden_scaffold:
        assert not (DOCS_SITE / relative_path).exists(), relative_path


def test_docs_site_constraints_preserve_safety_rules() -> None:
    combined = "\n".join(_read(DOCS_SITE / filename) for filename in CONSTRAINT_FILES)

    required_phrases = (
        "not a Fumadocs or Next.js application",
        "Do not add `package.json`",
        "Keep the docs unversioned",
        "Do not add telemetry",
        "Browser-cookie ban",
        "provider-write disabled status",
        "must not contact Google, Microsoft, CardDAV servers, or any contact provider",
    )
    for phrase in required_phrases:
        assert phrase in combined


def test_docs_site_command_routes_cover_readme_cli_commands() -> None:
    routes = _read(DOCS_SITE / "routes-and-layouts.md")

    for command_name in _readme_command_names():
        assert f"/commands/{command_name}" in routes
        assert f"ct {command_name}" in routes


def test_root_readme_documents_current_wave_cli_commands_exposed_by_cli() -> None:
    readme_commands = _readme_command_names()

    assert readme_commands == {
        "version",
        "doctor",
        "init",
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
    assert readme_commands <= _cli_subcommands()
