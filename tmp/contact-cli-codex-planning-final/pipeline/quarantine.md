# Quarantine

## Purpose

Invalid or suspicious records should not be discarded and should not enter the canonical graph.

## Quarantine reasons

- Invalid provider payload.
- Invalid vCard parse.
- Missing required remote ID.
- Invalid email/phone after normalization.
- Unsupported binary payload.
- Provider record exceeds configured size limit.
- Normalizer version error.

## Commands

```bash
ct quarantine list
ct quarantine show quarantine_123
ct quarantine retry quarantine_123
ct quarantine export --format jsonl
```

## Data retained

- Source account.
- Address book.
- Raw source record ID.
- Failure stage.
- Failure reason.
- Normalizer version.
- Redacted preview.
