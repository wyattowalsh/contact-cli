# Data Model Overview

## Storage layers

| Layer | Tables | Purpose |
|---|---|---|
| Source | `source_accounts`, `address_books`, `source_records`, `sync_states` | Provider/file truth and cursors |
| Canonical | `canonical_people`, `contact_points`, `organizations`, etc. | Local relationship graph |
| Decision | `merge_decisions`, `dedupe_candidates`, `conflicts` | Human/reversible decisions |
| Pipeline | `sync_runs`, `quarantine_records`, `outbound_mutations` | Pipeline state and recovery |
| Audit/search | `audit_events`, `search_documents`, FTS5 | Explainability and lookup |

## Modeling rule

Raw provider payloads are immutable snapshots. Canonical records are derived, user-editable, and auditable.
