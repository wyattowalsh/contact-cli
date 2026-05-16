# Freshness and Quality

## Freshness targets

| Source | Target |
|---|---|
| Manual local edits | immediate |
| File imports | after import command completes |
| Google/Microsoft/CardDAV | user-scheduled or manual sync |
| OS helpers | manual sync initially |

## Quality checks

- Raw payload JSON/vCard parse success.
- Stable remote IDs.
- Email normalization success.
- Phone normalization success.
- Duplicate candidate counts by source.
- Quarantine count by source and reason.
- Search index row count matches canonical people count.

## Commands

```bash
ct quality report
ct quality report --source google:personal --json
ct doctor --json
```
