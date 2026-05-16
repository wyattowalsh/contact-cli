# ADR 0001: Local-first canonical store

Status: accepted

## Decision

Use a local SQLite-backed canonical person graph as the primary user-facing source of truth.

## Rationale

Local-first storage gives users exportability, auditability, offline access, and provider independence.

## Consequences

- Provider sync must reconcile remote state into local canonical state.
- Local DB backups and migrations are product-critical.
- Remote providers are projections or sources, not the sole truth.
