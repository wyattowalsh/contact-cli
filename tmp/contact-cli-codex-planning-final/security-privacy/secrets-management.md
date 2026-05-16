# Secrets Management

## Storage

Use OS keychain through `keyring` for:

- OAuth refresh tokens.
- Access tokens if cached.
- Client secrets when unavoidable.
- iCloud/CardDAV app-specific passwords.

Config stores only:

- Keyring service name.
- Keyring username/ref.
- Source account id.
- Provider scopes.
- Account label.

## Redaction

Redact these strings in logs and support bundles:

- Access tokens.
- Refresh tokens.
- Auth codes.
- App-specific passwords.
- Cookies.
- Authorization headers.
- Email addresses unless user opts in.
- Phone numbers.
- Postal addresses.

## Commands

```bash
ct auth status
ct auth logout google:personal
ct auth rotate carddav:icloud
ct doctor --secrets
```

`ct doctor --secrets` should verify presence, not print secret values.
