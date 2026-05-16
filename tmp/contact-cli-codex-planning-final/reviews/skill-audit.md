# Skill Audit and Plan Critique

This audit applies the requested lenses: namer, python-conventions, simplify, honest-review, data-pipeline-architect, and database-architect.

## Executive findings

| Severity | Finding | Decision |
|---|---|---|
| Critical | “Use browser cookies by default” is unsafe when interpreted as cookie extraction/replay. | Replace with browser-assisted OAuth/device auth by default. Add ADR 0002 and auth policy. |
| Critical | Provider sync can corrupt contacts if raw records, remote versions, and cursors are not first-class. | Raw source records are mandatory before normalization. |
| Critical | Ambiguous dedupe can destroy relationships. | Dedupe must produce candidates and explanations; auto-merge only deterministic exact matches with undo. |
| High | A single `contacts` table is too lossy for multi-provider sync. | Use canonical person graph + field provenance + source records. |
| High | Bidirectional writes before read-only sync is a risk multiplier. | Milestones require read-only connector stabilization before writes. |
| Medium | `ct` is highly typeable but weak as a distinctive product/package name. | Keep `ct` as working binary/alias. Track naming separately. |
| Medium | Optional ML/embeddings can complicate privacy and dependencies. | Keep them optional extras with local-only defaults. |

## Namer lens

Context classification: **CLI Tool**.

Scoring priorities: typeability, registry/package availability, search distinctiveness, and phonetic clarity. The short binary `ct` is excellent for scripting but weak for discoverability and may collide with existing commands. Keep it as a working alias, not final brand.

Shortlist:

| Candidate | Strength | Risk | Recommendation |
|---|---|---|---|
| `ct` | Short, scriptable, mnemonic for contacts | Generic and collision-prone | Use as executable |
| `kith` | Strong semantic fit: friends/acquaintances | Existing KITH fashion brand and genealogy software adjacency | Do not use as final brand without clearance |
| `rolo` | Rolodex echo, short | Candy brand collision | Avoid as brand, maybe internal codename only |
| `cardex` | Clear card/index semantics | Kardex/CardEx collisions | Avoid |
| `contactctl` | Descriptive | Too long, awkward, not distinctive | Use as package slug only if needed |

Working convention in these docs: **product = Contact CLI, binary = `ct`, brand = TBD**.

## Python conventions lens

Recommended changes:

- Use `src/contact_cli/` package layout.
- Keep domain models separate from provider payload models.
- Use Pydantic for boundaries and SQLAlchemy models for persistence. Avoid making DB rows double as provider DTOs.
- Prefer dependency injection through constructors and protocols, not module globals.
- Use `StrEnum` for provider names, source modes, mutation states, and conflict states.
- Use `typing.NewType` or small frozen dataclasses for IDs where practical.
- Use async HTTP for provider adapters, but keep database transactions short and explicit.
- Add tests before broad abstractions.

## Simplify lens

Simplifications accepted:

- Do not build a plugin marketplace in v1. Use internal adapter registry first.
- Do not use external search services by default. Use SQLite FTS5.
- Do not start with AI enrichment. Keep optional and disabled.
- Do not create a full CRM pipeline object model in v1. Notes, tags, interactions, relationships, and org memberships are enough.
- Do not implement all OS helpers before cloud/open-protocol connectors.

Simplifications rejected:

- Do not collapse the schema into one contact row. That would break provenance, sync, dedupe, and provider mapping.
- Do not skip raw provider records. That would make conflict handling and replay unsafe.
- Do not silently auto-merge fuzzy matches. That would trade UX speed for irreversible data loss.

## Honest review lens

Main failure modes:

1. **Data loss through overconfident sync.** Mitigation: pull first, compare with raw snapshot, write through plans, use ETags/change keys, snapshot before bulk writes.
2. **Credential leakage.** Mitigation: no cookie extraction, keyring, redacted logs, no plaintext refresh tokens.
3. **Provider schema drift.** Mitigation: raw payload retention, adapter contract tests, schema versioned normalized payloads.
4. **Dedupe false positives.** Mitigation: deterministic auto-merge only, review queues, merge undo, saved explanations.
5. **Scope creep.** Mitigation: milestone gates and explicit non-goals.

## Data pipeline architect lens

The sync system is a pipeline, not just API calls. Each boundary must define contracts, checkpoints, replay, quarantine, and freshness targets.

Accepted pipeline shape:

```text
provider -> raw source record -> normalized source projection -> candidate match -> canonical graph -> outbound mutation plan -> provider write
```

Required pipeline artifacts:

- Source data contracts per adapter.
- Sync run checkpoints and cursor state.
- Quarantine table for invalid raw or normalized records.
- Replay mode from raw source records.
- Backfill mode after normalization or matching logic changes.
- Explicit freshness and drift reports.

## Database architect lens

The schema should be normalized to at least 3NF for core entities. JSON is acceptable for raw provider payloads and provider-specific capabilities, but not for fields that are frequently queried, constrained, or joined.

Accepted database decisions:

- SQLite WAL as default local store.
- Alembic migrations even for SQLite.
- Text ISO-8601 timestamps in SQLite.
- Foreign keys enabled on every connection.
- Partial and composite indexes for hot paths.
- FTS5 virtual table for search documents.
- Append-only audit events.

Watchlist:

- SQLite write concurrency is limited. Keep writes batched and short.
- FTS triggers must be tested across create/update/delete paths.
- Large raw payload retention may require pruning/export policies.
- Optional encrypted DB changes migration and support expectations.
