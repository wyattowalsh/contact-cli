# ADR 0007: Read-only before bidirectional sync

## Status

Accepted.

## Context

This decision affects correctness, safety, portability, or implementation sequencing.

## Decision

Every network provider ships read-only first. Writes require separate milestones, plans, and conflict tests.

## Consequences

- The implementation must follow this unless a replacement ADR is accepted.
- Tests should encode the safety or interoperability behavior where feasible.
- Documentation and command help should reflect the decision.
