# Privacy Model

## Default privacy posture

- Local-first storage.
- No cloud enrichment.
- No external embeddings by default.
- No analytics telemetry by default.
- Redacted logs and support bundles.
- Minimal OAuth scopes.

## Data retention

Retain raw provider records by default for audit and replay. Offer retention controls:

```bash
ct privacy retention show
ct privacy retention set raw-history 365d
ct privacy purge raw-history --older-than 365d --dry-run
```

## Support bundles

Support bundles default to redacted metadata:

- Schema version.
- App version.
- Provider names and modes.
- Sync run statuses.
- Error classes.
- Redacted stack traces.

They exclude:

- Tokens.
- Raw payloads.
- Contact PII.
- Notes.
- Attachments.

## User-facing promises

- The CLI will not silently upload contacts to enrichment services.
- The CLI will not read browser cookies.
- The CLI will show remote write plans before applying them.
- The CLI can export a backup before risky operations.
