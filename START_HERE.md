# Start Here

## The product

Contact CLI is a local-first contacts management CLI. It is designed to unify Google Contacts, Outlook/Microsoft 365 contacts, iCloud/CardDAV contacts, local OS contacts, vCard/CSV imports, notes, relationships, dedupe, and search without turning the user’s address book into an opaque cloud CRM.

## The shortest useful mental model

```text
provider records -> raw immutable snapshots -> normalized records -> canonical person graph -> sync plans -> audited provider writes
```

## Current naming decision

Use `ct` as the command and `contact_cli` as the Python import package. Keep product branding neutral until a real trademark, package registry, and search-collision review is completed.

## Build sequence

`TASKGRAPH.yaml` is authoritative. The high-level sequence remains:

1. Local store, CLI, config, migrations, FTS search.
2. vCard, CSV, and JSContact-ish import/export.
3. Deterministic dedupe and human review.
4. Google read-only sync.
5. Microsoft read-only sync.
6. Generic CardDAV read-only sync.
7. Conflict resolver and outbox writes.
8. Native macOS and Windows helpers.
9. TUI, graph workflows, optional ML dedupe, optional embeddings.

## Hardest risks

- Unsafe credential handling.
- Bad dedupe merges.
- Provider cursor misuse.
- Remote delete propagation.
- Lossy vCard/JSContact conversion.
- Schema churn without migration discipline.

## Auth rule

Browser-assisted auth is default. Cookie extraction is not allowed. The browser may use its own cookies internally during OAuth, but the CLI only receives OAuth/device/app-password/native-helper outputs.
