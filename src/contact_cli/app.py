"""Typer entrypoint for Contact CLI."""

from __future__ import annotations

import asyncio
import json
import sys
from dataclasses import asdict, is_dataclass
from pathlib import Path
from typing import Annotated, Any

import typer
from rich.console import Console
from rich.table import Table

from contact_cli import __version__
from contact_cli.audit.assurance import run_assurance
from contact_cli.config import get_app_paths
from contact_cli.contacts import ContactService
from contact_cli.db import SQLModelContactStore
from contact_cli.dedupe import generate_candidates
from contact_cli.dedupe.merge import build_merge_preview
from contact_cli.dedupe.models import ContactRecord, ReviewDecision
from contact_cli.dedupe.review import recommended_decision, record_review
from contact_cli.import_export import (
    export_contacts_csv,
    export_contacts_jscontact,
    export_contacts_vcard,
    import_contacts_csv,
    import_contacts_jscontact,
    import_contacts_vcard,
)
from contact_cli.providers import (
    CardDavFixtureProvider,
    GoogleFixtureProvider,
    MicrosoftFixtureProvider,
    OutboxOperation,
    OutboxOperationType,
    SourceMode,
    SyncCursor,
)
from contact_cli.sync import InMemoryRawRecordRepository, SyncPlanner, pull_and_store

SAFE_DEFAULTS = {
    "provider_writes_enabled": False,
    "browser_cookie_extraction_enabled": False,
    "telemetry_enabled": False,
}

console = Console()
json_console = Console(soft_wrap=True, width=10_000)
app = typer.Typer(
    name="ct",
    help="Local-first contacts management CLI.",
    no_args_is_help=True,
)


def _version_callback(value: bool) -> None:
    if value:
        console.print(__version__)
        raise typer.Exit()


@app.callback()
def cli(
    version_flag: Annotated[
        bool,
        typer.Option(
            "--version",
            callback=_version_callback,
            help="Show the Contact CLI version and exit.",
        ),
    ] = False,
) -> None:
    """Contact CLI root command."""
    _ = version_flag


def _json(payload: dict[str, Any]) -> str:
    return json.dumps(payload, sort_keys=True)


def _paths_payload(base_dir: Path | None) -> dict[str, Any]:
    paths = get_app_paths(base_dir)
    return {
        "version": __version__,
        "python": sys.version.split()[0],
        "config_dir": str(paths.config_dir),
        "data_dir": str(paths.data_dir),
        "cache_dir": str(paths.cache_dir),
        **SAFE_DEFAULTS,
    }


def _store_from_base_dir(base_dir: Path | None) -> SQLModelContactStore:
    paths = get_app_paths(base_dir)
    paths.create()
    store = SQLModelContactStore(paths.data_dir / "contacts.sqlite3")
    store.initialize()
    return store


def _serializable(value: Any) -> Any:
    if is_dataclass(value):
        return asdict(value)
    return value


def _contact_record(contact: Any) -> ContactRecord:
    return ContactRecord(
        contact_id=str(contact.id),
        display_name=contact.display_name,
        emails=(contact.email,) if contact.email else (),
        phones=(contact.phone,) if contact.phone else (),
        organization=contact.organization or "",
        source="local",
        fields={"notes": contact.notes} if contact.notes else {},
    )


def _candidate_payload(candidate: Any) -> dict[str, Any]:
    return {
        "left_id": candidate.left_id,
        "right_id": candidate.right_id,
        "blocking_keys": list(candidate.blocking_keys),
        "score": _serializable(candidate.score),
        "recommendation": recommended_decision(candidate).value,
    }


def _fixture_provider(provider: str, fixture_path: Path) -> Any:
    if provider == "google":
        return GoogleFixtureProvider(fixture_path=fixture_path)
    if provider == "microsoft":
        return MicrosoftFixtureProvider(fixture_path=fixture_path)
    if provider == "carddav":
        return CardDavFixtureProvider(fixture_path=fixture_path)
    msg = "provider must be one of: google, microsoft, carddav"
    raise typer.BadParameter(msg)


def _outbox_items(
    *, provider: Any, address_book_id: str, creates: int, updates: int, deletes: int
) -> tuple[OutboxOperation, ...]:
    items: list[OutboxOperation] = []
    for operation_type, count in (
        (OutboxOperationType.CREATE, creates),
        (OutboxOperationType.UPDATE, updates),
        (OutboxOperationType.DELETE, deletes),
    ):
        for index in range(1, count + 1):
            items.append(
                OutboxOperation.create(
                    operation_id=f"dry-run-{operation_type.value}-{index}",
                    source_account_id=provider.source_account_id,
                    address_book_id=address_book_id,
                    operation_type=operation_type,
                    canonical_person_id=f"local:{index}",
                    field_patch={"display_name": f"Dry Run {index}"},
                    source_version="fixture-version",
                    reason="CLI dry-run fixture plan",
                    remote_id=f"remote:{index}"
                    if operation_type != OutboxOperationType.CREATE
                    else None,
                )
            )
    return tuple(items)


def _render_contacts(contacts: list[Any], *, json_output: bool) -> None:
    if json_output:
        json_console.print(_json({"contacts": [_serializable(contact) for contact in contacts]}))
        return
    table = Table(title="Contacts")
    for column in ("id", "display_name", "email", "phone", "organization"):
        table.add_column(column)
    for contact in contacts:
        table.add_row(
            str(contact.id),
            contact.display_name,
            contact.email or "",
            contact.phone or "",
            contact.organization or "",
        )
    console.print(table)


@app.command()
def version() -> None:
    """Show the Contact CLI version."""
    console.print(__version__)


@app.command()
def doctor(
    json_output: Annotated[bool, typer.Option("--json", help="Emit JSON output.")] = False,
    base_dir: Annotated[
        Path | None,
        typer.Option("--base-dir", help="Inspect paths under this base directory."),
    ] = None,
) -> None:
    """Check local CLI readiness without inspecting credentials or contacting providers."""
    payload = _paths_payload(base_dir)
    if json_output:
        json_console.print(_json(payload))
        return

    table = Table(title="Contact CLI doctor")
    table.add_column("Check")
    table.add_column("Value")
    for key, value in payload.items():
        table.add_row(key, str(value))
    console.print(table)


@app.command()
def init(
    base_dir: Annotated[
        Path | None,
        typer.Option(
            "--base-dir", help="Create Contact CLI directories under this base directory."
        ),
    ] = None,
    json_output: Annotated[bool, typer.Option("--json", help="Emit JSON output.")] = False,
) -> None:
    """Create local config/data/cache directories without credentials or provider sync."""
    paths = get_app_paths(base_dir)
    paths.create()
    payload = {
        "config_dir": str(paths.config_dir),
        "data_dir": str(paths.data_dir),
        "cache_dir": str(paths.cache_dir),
        **SAFE_DEFAULTS,
    }
    if json_output:
        json_console.print(_json(payload))
        return

    console.print("Contact CLI initialized local directories")
    for key, value in payload.items():
        console.print(f"{key}: {value}")


@app.command()
def status(
    json_output: Annotated[bool, typer.Option("--json", help="Emit JSON output.")] = False,
    taskgraph: Annotated[Path, typer.Option("--taskgraph", help="Taskgraph path.")] = Path(
        "TASKGRAPH.yaml"
    ),
) -> None:
    """Show implementation safety status."""
    payload = {
        "waves": "safe-local-scaffold",
        "provider_writes_enabled": False,
        "browser_cookie_extraction_enabled": False,
        "telemetry_enabled": False,
        "taskgraph": str(taskgraph),
    }
    if json_output:
        json_console.print(_json(payload))
        return
    console.print("All waves have safe local scaffolding; provider writes remain disabled.")


@app.command("contact-add")
def contact_add(
    display_name: Annotated[str, typer.Argument(help="Display name for the local contact.")],
    email: Annotated[str | None, typer.Option("--email", help="Email address.")] = None,
    phone: Annotated[str | None, typer.Option("--phone", help="Phone number.")] = None,
    organization: Annotated[
        str | None, typer.Option("--organization", help="Organization name.")
    ] = None,
    notes: Annotated[str | None, typer.Option("--notes", help="Local note.")] = None,
    base_dir: Annotated[
        Path | None, typer.Option("--base-dir", help="Use a sandboxed Contact CLI base dir.")
    ] = None,
    json_output: Annotated[bool, typer.Option("--json", help="Emit JSON output.")] = False,
) -> None:
    """Add a local-only contact without provider writes."""
    contact = ContactService(_store_from_base_dir(base_dir)).add_contact(
        display_name=display_name,
        email=email,
        phone=phone,
        organization=organization,
        notes=notes,
    )
    if json_output:
        json_console.print(_json({"contact": _serializable(contact), **SAFE_DEFAULTS}))
        return
    console.print(f"Added local contact {contact.id}: {contact.display_name}")


@app.command("contact-show")
def contact_show(
    contact_id: Annotated[int, typer.Argument(help="Local contact id.")],
    base_dir: Annotated[
        Path | None, typer.Option("--base-dir", help="Use a sandboxed Contact CLI base dir.")
    ] = None,
    json_output: Annotated[bool, typer.Option("--json", help="Emit JSON output.")] = False,
) -> None:
    """Show one local contact."""
    contact = ContactService(_store_from_base_dir(base_dir)).get_contact(contact_id)
    if json_output:
        json_console.print(_json({"contact": _serializable(contact), **SAFE_DEFAULTS}))
        return
    _render_contacts([contact], json_output=False)


@app.command("contact-update")
def contact_update(
    contact_id: Annotated[int, typer.Argument(help="Local contact id.")],
    display_name: Annotated[
        str | None, typer.Option("--display-name", help="Display name.")
    ] = None,
    email: Annotated[str | None, typer.Option("--email", help="Email address.")] = None,
    phone: Annotated[str | None, typer.Option("--phone", help="Phone number.")] = None,
    organization: Annotated[
        str | None, typer.Option("--organization", help="Organization name.")
    ] = None,
    notes: Annotated[str | None, typer.Option("--notes", help="Local note.")] = None,
    base_dir: Annotated[
        Path | None, typer.Option("--base-dir", help="Use a sandboxed Contact CLI base dir.")
    ] = None,
    json_output: Annotated[bool, typer.Option("--json", help="Emit JSON output.")] = False,
) -> None:
    """Update a local contact without provider writes."""
    updates = {
        key: value
        for key, value in {
            "display_name": display_name,
            "email": email,
            "phone": phone,
            "organization": organization,
            "notes": notes,
        }.items()
        if value is not None
    }
    contact = ContactService(_store_from_base_dir(base_dir)).update_contact(contact_id, **updates)
    if json_output:
        json_console.print(_json({"contact": _serializable(contact), **SAFE_DEFAULTS}))
        return
    console.print(f"Updated local contact {contact.id}: {contact.display_name}")


@app.command("contact-delete")
def contact_delete(
    contact_id: Annotated[int, typer.Argument(help="Local contact id.")],
    execute: Annotated[bool, typer.Option("--execute", help="Apply the local delete.")] = False,
    base_dir: Annotated[
        Path | None, typer.Option("--base-dir", help="Use a sandboxed Contact CLI base dir.")
    ] = None,
    json_output: Annotated[bool, typer.Option("--json", help="Emit JSON output.")] = False,
) -> None:
    """Plan or execute a local-only contact delete. Defaults to dry-run."""
    result = ContactService(_store_from_base_dir(base_dir)).delete_contact(
        contact_id, dry_run=not execute
    )
    payload = {"result": _serializable(result), **SAFE_DEFAULTS}
    if json_output:
        json_console.print(_json(payload))
        return
    console.print(result.message)


@app.command("contacts")
def contacts(
    base_dir: Annotated[
        Path | None, typer.Option("--base-dir", help="Use a sandboxed Contact CLI base dir.")
    ] = None,
    json_output: Annotated[bool, typer.Option("--json", help="Emit JSON output.")] = False,
) -> None:
    """List local contacts."""
    service = ContactService(_store_from_base_dir(base_dir))
    _render_contacts(service.list_contacts(), json_output=json_output)


@app.command("search")
def search(
    query: Annotated[str, typer.Argument(help="Local contact search query.")],
    base_dir: Annotated[
        Path | None, typer.Option("--base-dir", help="Use a sandboxed Contact CLI base dir.")
    ] = None,
    json_output: Annotated[bool, typer.Option("--json", help="Emit JSON output.")] = False,
) -> None:
    """Search local contacts only."""
    service = ContactService(_store_from_base_dir(base_dir))
    _render_contacts(service.search(query), json_output=json_output)


def _import_result_payload(result: Any) -> dict[str, Any]:
    return {"import": _serializable(result), **SAFE_DEFAULTS}


@app.command("import-csv")
def import_csv_command(
    path: Annotated[Path, typer.Argument(help="CSV file to import.")],
    account_uid: Annotated[str, typer.Option("--account", help="Local source account id.")] = "csv",
    base_dir: Annotated[
        Path | None, typer.Option("--base-dir", help="Use a sandboxed Contact CLI base dir.")
    ] = None,
    json_output: Annotated[bool, typer.Option("--json", help="Emit JSON output.")] = False,
) -> None:
    """Import CSV contacts into the local store, preserving raw rows first."""
    store = _store_from_base_dir(base_dir)
    account = store.upsert_source_account("file", account_uid, "CSV Import")
    result = import_contacts_csv(store, path, source_account_id=account.id)
    payload = _import_result_payload(result)
    if json_output:
        json_console.print(_json(payload))
        return
    console.print(f"Imported {result.imported} contacts; quarantined {result.quarantined} rows.")


@app.command("import-vcard")
def import_vcard_command(
    path: Annotated[Path, typer.Argument(help="vCard file to import.")],
    account_uid: Annotated[
        str, typer.Option("--account", help="Local source account id.")
    ] = "vcard",
    base_dir: Annotated[
        Path | None, typer.Option("--base-dir", help="Use a sandboxed Contact CLI base dir.")
    ] = None,
    json_output: Annotated[bool, typer.Option("--json", help="Emit JSON output.")] = False,
) -> None:
    """Import vCard contacts into the local store, preserving raw cards first."""
    store = _store_from_base_dir(base_dir)
    account = store.upsert_source_account("file", account_uid, "vCard Import")
    result = import_contacts_vcard(store, path, source_account_id=account.id)
    payload = _import_result_payload(result)
    if json_output:
        json_console.print(_json(payload))
        return
    console.print(f"Imported {result.imported} contacts; quarantined {result.quarantined} cards.")


@app.command("export-csv")
def export_csv_command(
    path: Annotated[Path, typer.Argument(help="CSV file to write.")],
    base_dir: Annotated[
        Path | None, typer.Option("--base-dir", help="Use a sandboxed Contact CLI base dir.")
    ] = None,
    json_output: Annotated[bool, typer.Option("--json", help="Emit JSON output.")] = False,
) -> None:
    """Export local contacts to CSV without contacting providers."""
    store = _store_from_base_dir(base_dir)
    export_contacts_csv(store, path)
    payload = {"exported": len(store.list_contacts()), "path": str(path), **SAFE_DEFAULTS}
    if json_output:
        json_console.print(_json(payload))
        return
    console.print(f"Exported {payload['exported']} contacts to {path}.")


@app.command("export-vcard")
def export_vcard_command(
    path: Annotated[Path, typer.Argument(help="vCard file to write.")],
    base_dir: Annotated[
        Path | None, typer.Option("--base-dir", help="Use a sandboxed Contact CLI base dir.")
    ] = None,
    json_output: Annotated[bool, typer.Option("--json", help="Emit JSON output.")] = False,
) -> None:
    """Export local contacts to vCard without contacting providers."""
    store = _store_from_base_dir(base_dir)
    export_contacts_vcard(store, path)
    payload = {"exported": len(store.list_contacts()), "path": str(path), **SAFE_DEFAULTS}
    if json_output:
        json_console.print(_json(payload))
        return
    console.print(f"Exported {payload['exported']} contacts to {path}.")


@app.command("import-jscontact")
def import_jscontact_command(
    path: Annotated[Path, typer.Argument(help="JSContact JSON file to import.")],
    account_uid: Annotated[
        str, typer.Option("--account", help="Local source account id.")
    ] = "jscontact",
    base_dir: Annotated[
        Path | None, typer.Option("--base-dir", help="Use a sandboxed Contact CLI base dir.")
    ] = None,
    json_output: Annotated[bool, typer.Option("--json", help="Emit JSON output.")] = False,
) -> None:
    """Import JSContact-like JSON cards into the local store, preserving raw cards first."""
    store = _store_from_base_dir(base_dir)
    account = store.upsert_source_account("file", account_uid, "JSContact Import")
    result = import_contacts_jscontact(store, path, source_account_id=account.id)
    payload = _import_result_payload(result)
    if json_output:
        json_console.print(_json(payload))
        return
    console.print(f"Imported {result.imported} contacts; quarantined {result.quarantined} cards.")


@app.command("export-jscontact")
def export_jscontact_command(
    path: Annotated[Path, typer.Argument(help="JSContact JSON file to write.")],
    base_dir: Annotated[
        Path | None, typer.Option("--base-dir", help="Use a sandboxed Contact CLI base dir.")
    ] = None,
    json_output: Annotated[bool, typer.Option("--json", help="Emit JSON output.")] = False,
) -> None:
    """Export local contacts to JSContact-like JSON without contacting providers."""
    store = _store_from_base_dir(base_dir)
    export_contacts_jscontact(store, path)
    payload = {"exported": len(store.list_contacts()), "path": str(path), **SAFE_DEFAULTS}
    if json_output:
        json_console.print(_json(payload))
        return
    console.print(f"Exported {payload['exported']} contacts to {path}.")


@app.command("dedupe-candidates")
def dedupe_candidates_command(
    minimum_score: Annotated[
        float, typer.Option("--minimum-score", min=0.0, max=1.0, help="Minimum score.")
    ] = 0.35,
    base_dir: Annotated[
        Path | None, typer.Option("--base-dir", help="Use a sandboxed Contact CLI base dir.")
    ] = None,
    json_output: Annotated[bool, typer.Option("--json", help="Emit JSON output.")] = False,
) -> None:
    """Generate deterministic local dedupe candidates without merging anything."""
    contacts_list = ContactService(_store_from_base_dir(base_dir)).list_contacts()
    candidates = generate_candidates(
        [_contact_record(contact) for contact in contacts_list], minimum_score=minimum_score
    )
    payload = {
        "candidates": [_candidate_payload(candidate) for candidate in candidates],
        **SAFE_DEFAULTS,
    }
    if json_output:
        json_console.print(_json(payload))
        return
    table = Table(title="Dedupe candidates")
    for column in ("left", "right", "score", "recommendation", "reasons"):
        table.add_column(column)
    for candidate in candidates:
        table.add_row(
            candidate.left_id,
            candidate.right_id,
            f"{candidate.score.score:.4f}",
            recommended_decision(candidate).value,
            ", ".join(candidate.score.reasons),
        )
    console.print(table)


@app.command("dedupe-merge-preview")
def dedupe_merge_preview_command(
    primary_id: Annotated[int, typer.Argument(help="Primary local contact id.")],
    secondary_id: Annotated[int, typer.Argument(help="Secondary local contact id.")],
    base_dir: Annotated[
        Path | None, typer.Option("--base-dir", help="Use a sandboxed Contact CLI base dir.")
    ] = None,
    json_output: Annotated[bool, typer.Option("--json", help="Emit JSON output.")] = False,
) -> None:
    """Preview a reversible local merge without applying it."""
    service = ContactService(_store_from_base_dir(base_dir))
    preview = build_merge_preview(
        _contact_record(service.get_contact(primary_id)),
        _contact_record(service.get_contact(secondary_id)),
    )
    payload = {"merge_preview": _serializable(preview), **SAFE_DEFAULTS}
    if json_output:
        json_console.print(_json(payload))
        return
    console.print(f"Preview {preview.primary_id} <- {preview.secondary_id}")
    console.print(
        f"changes: {len(preview.changes)}; conflicts: {', '.join(preview.conflicts) or 'none'}"
    )


@app.command("dedupe-review")
def dedupe_review_command(
    left_id: Annotated[int, typer.Argument(help="Left local contact id.")],
    right_id: Annotated[int, typer.Argument(help="Right local contact id.")],
    decision: Annotated[ReviewDecision, typer.Option("--decision", help="Review decision.")],
    reviewer: Annotated[str, typer.Option("--reviewer", help="Reviewer name or handle.")],
    note: Annotated[str, typer.Option("--note", help="Optional reviewer note.")] = "",
    base_dir: Annotated[
        Path | None, typer.Option("--base-dir", help="Use a sandboxed Contact CLI base dir.")
    ] = None,
    json_output: Annotated[bool, typer.Option("--json", help="Emit JSON output.")] = False,
) -> None:
    """Record a human dedupe decision in the local audit trail; this never auto-merges."""
    store = _store_from_base_dir(base_dir)
    service = ContactService(store)
    records = [
        _contact_record(service.get_contact(left_id)),
        _contact_record(service.get_contact(right_id)),
    ]
    candidates = generate_candidates(records, minimum_score=0.0)
    if not candidates:
        raise typer.BadParameter("contacts do not form a dedupe candidate")
    resolution = record_review(candidates[0], decision, reviewer, note)
    if hasattr(store, "record_audit_event"):
        store.record_audit_event(
            event_type="dedupe.review_recorded",
            entity_type="dedupe_candidate",
            entity_id=None,
            message="Human dedupe review decision recorded; no merge applied.",
            payload=_serializable(resolution),
        )
    payload = {"review": _serializable(resolution), **SAFE_DEFAULTS}
    if json_output:
        json_console.print(_json(payload))
        return
    console.print(f"Recorded {decision.value} for {left_id}/{right_id}; no merge applied.")


@app.command("provider-fixture-pull")
def provider_fixture_pull_command(
    provider_name: Annotated[str, typer.Argument(help="Provider: google, microsoft, or carddav.")],
    fixture_path: Annotated[Path, typer.Argument(help="Sanitized fixture JSON path.")],
    delta_cursor: Annotated[
        str | None, typer.Option("--delta-cursor", help="Pull delta cursor.")
    ] = None,
    json_output: Annotated[bool, typer.Option("--json", help="Emit JSON output.")] = False,
) -> None:
    """Pull sanitized provider fixtures through the read-only adapter contract."""
    provider = _fixture_provider(provider_name, fixture_path)

    async def run() -> dict[str, Any]:
        book = (await provider.discover())[0]
        repository = InMemoryRawRecordRepository()
        summary = await pull_and_store(
            provider,
            book,
            repository,
            cursor=SyncCursor(delta_cursor) if delta_cursor else None,
        )
        batch = repository.batches[0]
        return {
            "provider": provider.provider,
            "address_book_id": book.address_book_id,
            "stored_records": summary.stored_records,
            "stored_deletions": summary.stored_deletions,
            "cursor_value": summary.cursor_value,
            "warnings": list(batch.provider_warnings),
            **SAFE_DEFAULTS,
        }

    payload = asyncio.run(run())
    if json_output:
        json_console.print(_json(payload))
        return
    console.print(
        f"Pulled {payload['stored_records']} records and "
        f"{payload['stored_deletions']} deletions from {payload['provider']} fixture."
    )


@app.command("sync-plan-fixture")
def sync_plan_fixture_command(
    provider_name: Annotated[str, typer.Argument(help="Provider: google, microsoft, or carddav.")],
    fixture_path: Annotated[Path, typer.Argument(help="Sanitized fixture JSON path.")],
    outbound_create: Annotated[int, typer.Option("--outbound-create", min=0)] = 0,
    outbound_update: Annotated[int, typer.Option("--outbound-update", min=0)] = 0,
    outbound_delete: Annotated[int, typer.Option("--outbound-delete", min=0)] = 0,
    conflicts: Annotated[int, typer.Option("--conflicts", min=0)] = 0,
    json_output: Annotated[bool, typer.Option("--json", help="Emit JSON output.")] = False,
) -> None:
    """Build a dry-run sync plan from provider fixtures and synthetic outbox counts."""
    provider = _fixture_provider(provider_name, fixture_path)

    async def run() -> dict[str, Any]:
        book = (await provider.discover())[0]
        batch = await provider.pull_full(book)
        plan = SyncPlanner().create_plan(
            provider=provider,
            mode=SourceMode.BIDIRECTIONAL,
            pull_batch=batch,
            outbox=_outbox_items(
                provider=provider,
                address_book_id=book.address_book_id,
                creates=outbound_create,
                updates=outbound_update,
                deletes=outbound_delete,
            ),
            conflicts=conflicts,
        )
        return {"sync_plan": _serializable(plan), **SAFE_DEFAULTS}

    payload = asyncio.run(run())
    if json_output:
        json_console.print(_json(payload))
        return
    plan = payload["sync_plan"]
    console.print(
        f"Dry-run plan: {plan['remote_changes']} remote changes, "
        f"{plan['outbound_total']} outbound items, risk={plan['risk']}"
    )


@app.command("audit-assure")
def audit_assure_command(
    repo_root: Annotated[
        Path, typer.Option("--repo-root", help="Repository root to assure.")
    ] = Path("."),
    json_output: Annotated[bool, typer.Option("--json", help="Emit JSON output.")] = False,
) -> None:
    """Run deterministic local v1 assurance checks; exits nonzero on warnings or errors."""
    report = run_assurance(repo_root)
    payload = {"assurance": _serializable(report), **SAFE_DEFAULTS}
    if json_output:
        json_console.print(_json(payload))
    else:
        console.print(f"Assurance status: {report.status}")
        for check in report.checks:
            console.print(f"[green]✓[/green] {check}")
        for warning in report.warnings:
            console.print(f"[yellow]![/yellow] {warning}")
        for error in report.errors:
            console.print(f"[red]✗[/red] {error}")
    if not report.passed:
        raise typer.Exit(code=1)


def command_names() -> set[str]:
    """Return registered top-level command names for documentation tests."""
    names: set[str] = set()
    for command in app.registered_commands:
        if command.name is not None:
            names.add(command.name)
        elif command.callback is not None:
            names.add(getattr(command.callback, "__name__", "").replace("_", "-"))
    names.discard("")
    return names


def main() -> None:
    """Console script entrypoint."""
    app()


if __name__ == "__main__":
    main()
