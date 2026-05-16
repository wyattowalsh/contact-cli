# Honest Review Findings

## Critical risks

### 1. Cookie reuse is a credential-theft pattern

A browser cookie is a session credential. A CLI that extracts and replays it trains users to approve behavior that malware also wants. The product should use the browser as an external authorization context, not as a credential source.

### 2. Provider writes can cascade bad state

One bad merge can be pushed to Google, Microsoft, iCloud, and local OS stores. Therefore provider writes require sync plans, snapshots, and field-level conflict handling.

### 3. Fuzzy dedupe false positives are worse than false negatives

A missed duplicate is annoying. A merged employer, spouse, or investor record can be damaging. Default thresholds should bias toward review.

## Medium risks

- Provider APIs may change field behavior or quotas.
- CardDAV servers vary substantially in discovery and sync-token support.
- macOS/Windows local APIs require permission and packaging work.
- Optional ML libraries can add dependency and platform friction.

## Accepted trade-offs

- SQLite is chosen despite write concurrency limits because local-first portability dominates.
- JSContact-like canonical modeling is chosen despite vCard ubiquity because JSON is easier to validate, diff, and evolve.
- Provider-specific adapters are chosen over a universal contact API because semantics differ too much across providers.
