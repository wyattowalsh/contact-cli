# Data Pipeline Architecture

Applied skill: `data-pipeline-architect`.

## Processing model

Contact CLI uses a hybrid pipeline:

- Batch-like full sync for first import, recovery, and migrations.
- Incremental micro-batch sync for provider changes.
- Event-sourced local audit stream for replay and support bundles.

This is not a streaming system in v1. Provider deltas are pulled and processed in bounded batches.

## Producer-consumer contracts

| Boundary | Contract |
|---|---|
| Provider -> raw storage | Provider, account, book, remote id, remote version, payload type, payload hash, fetched_at. |
| Raw storage -> normalizer | Raw payload is immutable and parser version is explicit. |
| Normalizer -> validator | Facts are typed, source-linked, and may include unknown extension fields. |
| Validator -> matcher | Invalid records enter quarantine with reason and retryability. |
| Matcher -> canonical graph | Candidate links include rule ids and score evidence. |
| Canonical graph -> search index | Search document records source update and index version. |
| Canonical graph -> outbox | Remote patch includes idempotency key and expected remote version. |

## Replay strategy

Replay must be possible from raw records for:

- New normalizer versions.
- New dedupe algorithms.
- Search index rebuilds.
- Provider mapping bug fixes.

Replay must not blindly re-emit provider writes. Provider writes require an explicit outbox replay command and should default to dry-run.

## Quarantine behavior

Records enter quarantine when:

- Payload is malformed.
- Required provider identifiers are missing.
- vCard parsing fails.
- A field violates the canonical schema.
- A provider record maps to multiple incompatible person identities.

Quarantine stores:

- Source record version id.
- Error class and message.
- Parser/normalizer version.
- Retryable flag.
- Redacted preview.

## Checkpoints

Checkpoints are stage-specific:

- Provider page token or delta token.
- Raw record content hash.
- Normalizer version.
- Matcher version.
- Search index version.
- Migration revision.

Do not conflate provider cursor state with local canonical state.

## Freshness SLOs

Suggested defaults:

| Source mode | Freshness target |
|---|---|
| Manual/local | immediate |
| Provider read-only | user-triggered, no background daemon in v1 |
| Provider bidirectional | user-triggered, resumable |
| Native helper | user-triggered shadow sync |

A background daemon is a later feature and should require separate security review.
