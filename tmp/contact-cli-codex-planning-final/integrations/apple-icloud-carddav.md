# Apple iCloud Contacts

## Position

Use CardDAV for iCloud cloud contacts. Do not scrape iCloud web or reuse browser cookies.

## Auth

Use one of:

- Apple-supported third-party app authorization if available for the account and app class.
- App-specific password for iCloud Contacts access.

Store the credential in OS keychain.

## Source command

```bash
ct source add carddav icloud \
  --username user@example.com \
  --mode bidirectional
```

The CLI should discover the server where possible and allow explicit server URL override.

## Write safety

Use CardDAV `If-Match` with the last seen ETag. If ETag mismatch occurs:

1. Pull latest vCard.
2. Store raw version.
3. Run three-way merge.
4. Queue conflict if needed.

## Interaction with macOS Contacts

If the same iCloud account is also present in macOS Contacts, avoid duplicate ingestion. Prefer direct CardDAV for cloud sync and use macOS local helper in shadow mode for local-only containers.
