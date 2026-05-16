# ADR 0005: SQLite FTS5 default search

## Status

Accepted.

## Context

This decision affects correctness, safety, portability, or implementation sequencing.

## Decision

Use FTS5 as the default local search backend. Optional semantic/vector search must be local or explicit opt-in.

## Consequences

- The implementation must follow this unless a replacement ADR is accepted.
- Tests should encode the safety or interoperability behavior where feasible.
- Documentation and command help should reflect the decision.
