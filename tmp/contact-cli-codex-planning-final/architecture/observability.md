# Observability

## Local observability goals

- Explain every sync run.
- Explain every merge decision.
- Diagnose provider errors without leaking secrets.
- Allow users to export redacted debug bundles.

## Events

Use structured local events:

```json
{
  "event": "sync.pull.completed",
  "sync_run_id": "sync_123",
  "source": "google:personal",
  "records_seen": 1234,
  "records_changed": 12,
  "quarantined": 1
}
```

## Redaction

Always redact:

- tokens,
- cookies,
- passwords,
- Authorization headers,
- provider refresh tokens,
- app-specific passwords.

Debug bundles should optionally redact contact PII, replacing emails/phones with stable hashes.
