# ADR 0006: Provider adapters behind contract

## Status

Accepted.

## Context

This decision affects correctness, safety, portability, or implementation sequencing.

## Decision

Hide providers behind a typed adapter protocol that returns raw changes, cursors, capabilities, and push results.

## Consequences

- The implementation must follow this unless a replacement ADR is accepted.
- Tests should encode the safety or interoperability behavior where feasible.
- Documentation and command help should reflect the decision.
