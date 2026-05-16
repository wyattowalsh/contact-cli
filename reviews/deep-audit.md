# Deep Audit

## Scope

This audit reviews the planning bundle under `tmp/contact-cli-codex-planning-final/`, the root taskgraph, and the current implementation. It is intentionally evidence-based: it separates safe local scaffolding from production-complete provider sync.

## External references checked

- Python `sqlite3` documentation: `Connection.row_factory`, transaction behavior, and `sqlite3.Row` support.
- SQLModel official documentation: engine creation, `SQLModel.metadata.create_all(engine)`, and short-lived `Session` usage.
- RFC 6350 vCard format: `FN`, `N`, `EMAIL`, `TEL`, `ORG`, and `NOTE` are part of the vCard data model.
- Google People API `people.connections.list`: sync tokens can retrieve changed resources and expired sync tokens require full sync recovery.
- Microsoft Graph delta query documentation: delta links/tokens represent change-tracking state.

## Findings

| Area | Status | Evidence | Required follow-up |
| --- | --- | --- | --- |
| Governance | Acceptable scaffold | `TASKGRAPH.yaml` is authoritative and carries the cookie, provider-write, raw-record, provenance, and docs constraints. | Add per-task owners and acceptance evidence before claiming production completion. |
| CLI | Improved | The CLI is now Typer/Rich-backed and exposes safe `version`, `doctor`, `init`, and `status` commands. | Add service-backed commands for contacts/import/search once UX contracts are finalized. |
| Storage | Stronger scaffold | SQLite schema includes source accounts, raw records, contacts, audit events, outbox, and an FTS5-backed search index with fallback; SQLModel table classes and repository are now available for migration toward SQLAlchemy/Alembic. | Replace ad-hoc schema creation with Alembic migrations before schema churn. |
| Import/export | Partial | CSV and vCard imports persist raw payloads first and quarantine malformed records. | Expand vCard parsing for folding, parameters, multiple values, encodings, and lossless unknown fields. |
| Dedupe | Safe baseline | Dedupe is deterministic, review-oriented, and non-destructive. | Add evaluation fixtures and calibrated thresholds before recommending auto-merge. |
| Providers | Safe read-only | Google, Microsoft, CardDAV, and fake providers are fixture-backed only; push is disabled. | Implement live read-only OAuth/API adapters only after official-doc scope review and sanitized fixture tests. |
| Provider writes | Blocked by design | `ProviderWriteDisabled` is the only remote-write behavior. | Do not enable until pull-first verification, conflict review, dry-run, fixture, and outbox tests are complete. |
| Security/privacy | Improved | Secret redaction no longer preserves replayable suffixes; cookie dependency denylist is tested. | Add support-bundle redaction tests and dependency scanning in CI. |
| Docs-site | Constraints only | Docs-site files intentionally define constraints and do not scaffold a Next/Fumadocs app. | Keep docs unversioned unless a future task explicitly versions curated docs. |

## Critique of previous implementation

1. Marking every wave as "completed" was too broad. The current code is safe local scaffolding, not production-complete live sync or provider writes.
2. The previous CLI drifted from the plan's Typer/Rich stack. It has been realigned with Typer and Rich.
3. Search was substring-only even though the plan calls for SQLite FTS5 by default. FTS5-backed local search has been added with a fallback path.
4. Secret redaction preserved trailing secret characters. That is inappropriate for cookies/tokens and has been tightened to full secret redaction.
5. The docs-site work should remain constraints-only until routes, MDX components, export policy, and deployment constraints are accepted.

## Current conclusion

The repository now has a safer, better-aligned implementation scaffold for all waves in the planning bundle. It is suitable for local unit-tested iteration. It is not yet suitable for live provider credentials, live provider sync, or provider writes.


## Progress update — 2026-05-16

The implementation has moved beyond a pure scaffold for local workflows: contact CRUD and CSV/vCard import/export are available through `ct` and persist through the SQLModel store. Provider integrations remain deliberately fixture-only, and provider writes remain disabled. The taskgraph now records completed subtasks, deferred subtasks, evidence files, and safety gates for every wave so future work can target the remaining production gaps directly.

## Exhaustive v1 review update — 2026-05-16

The v1 implementation has now been reviewed against every wave in the planning taskgraph with the explicit constraint that no legacy or migration compatibility layer is needed yet. The current schema is therefore created in place for v1 development, and migration/Alembic work is intentionally deferred until a future schema-evolution task.

### What changed after critique

- Import/export now includes JSContact-like JSON alongside CSV and vCard. Each imported object is stored as a raw source record before normalization, malformed identity-less cards are quarantined, and export is deterministic.
- The CLI now exposes dedupe candidate generation, non-destructive merge preview, and human review recording. Review decisions append audit events and do not auto-merge records.
- The CLI now exposes sanitized provider fixture pulls and dry-run fixture sync plans so read-only provider and outbound-planning waves can be exercised without network access or credentials.
- Docs and route constraints now cover the expanded command surface.

### Remaining risks and critiques

| Area | Current v1 position | Risk | Follow-up before production |
| --- | --- | --- | --- |
| Canonical graph | A compact contact projection is implemented. | Multi-value fields and field-level provenance are not yet first-class rows. | Add person/name/contact-point/provenance tables before live provider normalization. |
| vCard/JSContact | Common fields are supported. | Unknown fields, vCard folding, parameters, encodings, and multiple values are not losslessly round-tripped. | Add lossless source-retention export modes and broader parser fixtures. |
| Dedupe | Safe, deterministic, human-gated. | Scores are not calibrated on a labeled corpus; exact email alone still needs review. | Add evaluation fixtures, RapidFuzz calibration, and persisted review queues. |
| Provider reads | Fixture adapters exercise contracts. | No live OAuth/API implementation exists. | Build live read-only adapters only from official provider docs and sanitized recordings. |
| Provider writes | Disabled by contract. | Outbox push execution is intentionally absent. | Add pull-first version verification, conflict review persistence, approval UX, and provider fixture write tests before any live write path. |
| Security | Cookie extraction remains banned; no telemetry exists. | Support-bundle redaction and dependency scanning are not automated in CI. | Add CI security checks and redacted diagnostics fixtures. |

### Assurance result

The audit/test/assure loop now includes `ct audit-assure --json`; it reports passed status with empty warnings and empty errors for the v1 scope.

### Conclusion

All planned waves now have an executable v1 path in the repository, but production provider sync remains deliberately blocked. The implementation is suitable for local-first CRUD, raw-first file import/export, fixture-backed provider analysis, dry-run sync planning, and audited dedupe review. It must not be represented as production-ready live sync or provider-write software until the gated follow-ups above are completed.
