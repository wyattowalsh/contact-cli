# Google People API Connector

## Position

Use Google People API as the primary Google Contacts connector. Do not use Google browser cookies or scrape contacts.google.com.

## Supported account types

- Personal Google accounts.
- Google Workspace accounts, subject to admin and OAuth app configuration.

## Read flow

```text
people.connections.list("people/me")
  with personFields = metadata,names,emailAddresses,phoneNumbers,addresses,organizations,birthdays,urls,relations,biographies,memberships,photos
  with requestSyncToken = true on full sync
  then page through results
  store nextSyncToken after durable raw storage
```

## Incremental flow

```text
people.connections.list("people/me", syncToken=stored_token)
```

If Google returns token-expired behavior, run full sync. Do not delete canonical people just because a token expired.

## Write flow

- Read latest contact if needed.
- Build a Person payload with only supported fields.
- Include `person.metadata.sources.etag` when updating or deleting.
- Use update masks.
- Send mutate requests sequentially per account.
- Store returned Person payload as a new raw source record version.

## Other Contacts

Other Contacts should be a separate source mode. They are not the same as user-managed contacts.

Commands:

```bash
ct source add google personal --mode bidirectional
ct source add google-other personal --mode read-only
ct google other list
ct google other promote otherContacts/c123 --dry-run
```

## Provider-specific risks

- Search endpoint cache semantics are provider-specific. Prefer local FTS for CLI search.
- Sync writes may not appear immediately in incremental sync.
- Scopes and app verification may affect release timeline.
- Contact group membership semantics need dedicated tests.
