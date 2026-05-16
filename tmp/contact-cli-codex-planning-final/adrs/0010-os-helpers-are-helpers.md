# ADR 0010: OS helpers are helpers

## Status

Accepted.

## Context

This decision affects correctness, safety, portability, or implementation sequencing.

## Decision

macOS and Windows integrations use small native helpers. The Python CLI remains the orchestrator and source of planning truth.

## Consequences

- The implementation must follow this unless a replacement ADR is accepted.
- Tests should encode the safety or interoperability behavior where feasible.
- Documentation and command help should reflect the decision.
