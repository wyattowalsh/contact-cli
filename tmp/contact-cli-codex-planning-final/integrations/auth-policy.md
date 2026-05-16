# Auth Policy

## Approved auth methods

| Method | Use for |
|---|---|
| Browser-assisted OAuth authorization code with PKCE | Google, Microsoft, other OAuth providers. |
| Device code flow | Headless machines or SSH sessions. |
| Provider SDK token cache plus OS keychain | Microsoft MSAL, Google auth. |
| App-specific password | iCloud/CardDAV where supported. |
| Native OS permission prompt | macOS Contacts, Windows ContactStore helpers. |
| Manual vCard/CSV file import | Offline sources. |

## Prohibited auth methods

- Reading browser cookie databases.
- Decrypting browser cookie stores.
- Replaying service cookies.
- Scraping provider web UIs as a sync strategy.
- Storing OAuth refresh tokens in plaintext config.
- Logging access tokens, refresh tokens, auth codes, app passwords, or cookies.

## Credential storage

- Use `keyring` for tokens and app-specific passwords.
- Store only a keyring reference in config.
- Store provider scopes and account subject in DB for audit.
- Provide `ct auth revoke` instructions per provider.

## Scope posture

Request the minimum scopes for the selected mode:

- Read-only source mode: read scopes only.
- Bidirectional mode: read/write scopes.
- Publish mode: write scope only if provider supports it safely.

## Token refresh

- Refresh just-in-time.
- Do not refresh in background in v1.
- On auth failure, pause sync and explain re-auth steps.
