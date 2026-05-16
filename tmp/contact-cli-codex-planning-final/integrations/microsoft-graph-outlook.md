# Microsoft Graph Outlook Contacts Connector

## Position

Use Microsoft Graph for Outlook.com, Microsoft 365, and work/school contacts. Do not use browser cookies or scrape Outlook web UIs.

## Read endpoints

```http
GET /me/contacts
GET /me/contactFolders
GET /me/contactFolders/{id}/contacts
```

## Delta sync

```http
GET /me/contactFolders/{id}/contacts/delta
```

Persist the complete `@odata.deltaLink` returned by Graph. Do not parse and store only a token unless the SDK requires it and the original URL is also preserved.

## Write endpoints

```http
POST /me/contacts
PATCH /me/contacts/{id}
DELETE /me/contacts/{id}
POST /me/contactFolders/{id}/contacts
```

## Auth

Use Microsoft identity platform browser auth or device code flow through MSAL. Store tokens in OS keychain or the most secure available MSAL cache integration.

## Provider-specific risks

- Personal Outlook and work/school accounts can differ in tenant policy.
- Admin consent may be required in organizations.
- The Graph contact model may not preserve all Outlook desktop/PST fields.
- Outlook classic COM integration is separate and fallback-only.
