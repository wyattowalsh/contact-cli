# Simplify Review

## Simplifications applied

- Reduced architecture to clear layers and boundaries.
- Deferred plugins, embeddings, native writes, background daemon, and ML dedupe.
- Made provider writes outbox-based instead of mixing writes into sync reads.
- Made browser auth policy explicit and simple.
- Chose SQLite FTS5 first, advanced search later.

## Complexity intentionally retained

- Raw record storage.
- Provenance.
- Conflict resolution.
- Outbox operations.
- Dedupe review.

These are not accidental complexity. They prevent data loss and unsafe sync behavior.
