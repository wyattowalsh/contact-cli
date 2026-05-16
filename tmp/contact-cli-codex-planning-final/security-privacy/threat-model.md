# Threat Model

## Assets

- Contact names, emails, phones, addresses, birthdays, notes, and relationships.
- OAuth refresh tokens and access tokens.
- App-specific passwords.
- Raw provider payloads.
- Local DB and backups.
- Export files.

## Trust boundaries

| Boundary | Risk |
|---|---|
| Browser -> CLI OAuth callback | CSRF, auth code interception. |
| CLI -> provider APIs | token leakage, rate limits, remote validation errors. |
| Provider -> raw storage | malformed payloads, provider bugs. |
| Raw -> canonical | normalization bugs, data loss. |
| Canonical -> provider outbox | destructive writes, conflict overwrites. |
| CLI -> terminal/logs | sensitive data exposure. |
| Local DB -> support bundle | accidental PII leakage. |

## High-priority threats

1. Token leakage through logs or config.
2. Browser cookie exfiltration.
3. Silent remote deletion or overwrite.
4. Incorrect dedupe merge.
5. Lossy import/export.
6. Malicious or malformed vCard payload.
7. Provider replay or duplicate creates after retry.
8. Unredacted support bundles.

## Controls

- Keyring for secrets.
- Redaction by default.
- Dry-run and confirmation for destructive ops.
- ETag/changeKey/If-Match for provider writes.
- Immutable raw records.
- Merge undo.
- Quarantine invalid records.
- Dependency review.
- Local-only optional ML.

## Open security questions

- Whether to offer SQLCipher in first release or as optional extra.
- How to safely package native helpers.
- How to sign native helper binaries.
- How much raw provider payload to retain by default.
