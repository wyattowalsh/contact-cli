# Optional Semantic Search

## Position

Embeddings are optional and disabled by default.

## Use cases

- Search notes by concept.
- Find contacts related to a topic.
- Recall vague descriptions such as "the founder I met at the AI event".

## Privacy constraints

- Local embedding model by default.
- No external embedding API without explicit opt-in.
- Do not embed secrets, raw provider payloads, or redacted fields.
- Provide `ct embeddings purge`.

## Storage

Use an optional local vector index. Store embedding model id, vector dimension, and index version.

## Rollout

P2 only. FTS5 must be complete first.
