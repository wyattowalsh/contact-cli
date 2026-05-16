"""Non-destructive merge preview and undo records."""

from __future__ import annotations

from typing import Any

from contact_cli.dedupe.models import ContactRecord, FieldChange, MergePreview, UndoMergeRecord


def _unique(values: tuple[str, ...]) -> tuple[str, ...]:
    seen: set[str] = set()
    output: list[str] = []
    for value in values:
        key = value.strip().casefold()
        if key and key not in seen:
            seen.add(key)
            output.append(value)
    return tuple(output)


def build_merge_preview(primary: ContactRecord, secondary: ContactRecord) -> MergePreview:
    """Build a local-only preview of how secondary data would enrich primary data."""
    changes: list[FieldChange] = []
    conflicts: list[str] = []

    merged_emails = _unique(primary.emails + secondary.emails)
    if merged_emails != primary.emails:
        changes.append(
            FieldChange(
                "emails", primary.emails, merged_emails, (primary.contact_id, secondary.contact_id)
            )
        )

    merged_phones = _unique(primary.phones + secondary.phones)
    if merged_phones != primary.phones:
        changes.append(
            FieldChange(
                "phones", primary.phones, merged_phones, (primary.contact_id, secondary.contact_id)
            )
        )

    for field_name in ("display_name", "organization"):
        before = getattr(primary, field_name)
        after = before or getattr(secondary, field_name)
        if before and getattr(secondary, field_name) and before != getattr(secondary, field_name):
            conflicts.append(field_name)
        if after != before:
            changes.append(FieldChange(field_name, before, after, (secondary.contact_id,)))

    merged_fields: dict[str, Any] = dict(primary.fields)
    for key, value in secondary.fields.items():
        if key not in merged_fields:
            merged_fields[key] = value
        elif merged_fields[key] != value:
            conflicts.append(f"fields.{key}")
    if merged_fields != primary.fields:
        changes.append(
            FieldChange(
                "fields", primary.fields, merged_fields, (primary.contact_id, secondary.contact_id)
            )
        )

    return MergePreview(
        primary_id=primary.contact_id,
        secondary_id=secondary.contact_id,
        changes=tuple(changes),
        conflicts=tuple(sorted(set(conflicts))),
    )


def build_undo_record(
    primary_before: ContactRecord, secondary_before: ContactRecord, preview: MergePreview
) -> UndoMergeRecord:
    """Capture pre-merge local snapshots for reversible operations."""
    if (
        preview.primary_id != primary_before.contact_id
        or preview.secondary_id != secondary_before.contact_id
    ):
        msg = "preview ids must match the supplied pre-merge snapshots"
        raise ValueError(msg)
    return UndoMergeRecord(
        primary_before=primary_before, secondary_before=secondary_before, preview=preview
    )
