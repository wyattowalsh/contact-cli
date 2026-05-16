# Replay and Backfill

## Replay normalization

Use when normalizer logic changes.

```bash
ct replay normalize --source google:personal --normalizer google_people:v2 --dry-run
ct replay normalize --source google:personal --normalizer google_people:v2 --yes
```

## Replay matching

Use when dedupe strategy changes.

```bash
ct replay match --strategy deterministic_v2 --dry-run
```

## Rebuild search

Use after search document schema changes.

```bash
ct search rebuild --dry-run
ct search rebuild --yes
```

## Backfill constraints

- Backfills are local-only unless explicitly followed by a provider write plan.
- Backfills must write audit events.
- Backfills must be resumable.
- Backfills must not delete raw records.
