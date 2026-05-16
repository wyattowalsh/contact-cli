# ADR 0009: No telemetry by default

## Status

Accepted.

## Context

This decision affects correctness, safety, portability, or implementation sequencing.

## Decision

Do not collect analytics or contact metadata by default. Debug bundles are local and redacted unless explicitly configured.

## Consequences

- The implementation must follow this unless a replacement ADR is accepted.
- Tests should encode the safety or interoperability behavior where feasible.
- Documentation and command help should reflect the decision.
