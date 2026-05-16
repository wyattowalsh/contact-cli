# ADR 0003: Store raw records before normalization

Status: accepted

## Decision

Every imported or synced provider record is stored raw before normalization.

## Rationale

Raw storage enables replay, debugging, lossless exports, better migrations, and auditability.

## Consequences

- More storage is used.
- Redaction and retention controls are required.
- Normalizer bugs can be fixed by replaying raw history.
