# Applied Skill Synthesis

The uploaded skills were applied as review lenses over the original contacts CLI plan.

## Namer

Result: use **Contact CLI** as the neutral product label, `ct` as executable, `contact_cli` as the Python package, and keep brand naming TBD until clearance. Availability remains unverified.

## Python conventions

Result: enforce `uv`, `pyproject.toml`, `uv run`, Ruff, `uv run ty check`, and pytest. Keep optional dependencies behind extras.

## Simplify

Result: reduce the core architecture to three durable layers:

```text
raw records -> normalized facts -> canonical graph
```

Avoid premature plugin systems, background daemons, embeddings, native writes, and ML dedupe until the local and sync kernels are stable.

## Honest review

Result: the biggest risk in the original plan was the phrase "use browser cookies by default." The refined plan replaces it with browser-assisted OAuth and an explicit cookie-extraction prohibition. Other high-risk areas are remote deletes, lossy vCard conversion, incorrect dedupe merges, and provider cursor misuse.

## Data pipeline architect

Result: sync is modeled as a staged pipeline with contracts, checkpoints, quarantine, replay, and lineage.

## Database architect

Result: use normalized relational tables for graph entities, raw source records, sync state, outbox, provenance, and audit. Use FTS5 for search and avoid speculative denormalization.
