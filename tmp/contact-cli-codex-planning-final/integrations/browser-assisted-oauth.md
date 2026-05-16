# Browser-Assisted OAuth, Not Browser Cookie Auth

## Decision

Contact CLI should open the user's browser for OAuth/OIDC sign-in by default, but must not access browser cookie storage.

## Why

External browser OAuth gives users SSO benefits while preserving a security boundary. The CLI receives an OAuth authorization code or completes a device flow. It never sees the browser's cookies or page contents.

## Desktop flow

```text
ct source add google personal
  -> generate PKCE code verifier/challenge
  -> open system browser to provider authorization URL
  -> local loopback callback or manual code
  -> exchange code for tokens
  -> store refresh token in OS keychain
  -> store account metadata in DB
```

## Headless flow

```text
ct source add microsoft work --device-code
  -> show code and URL
  -> user completes consent in browser
  -> CLI polls provider token endpoint
  -> store token in OS keychain
```

## Local callback safety

- Bind loopback callback to `127.0.0.1` or `[::1]`.
- Use random port.
- Require state parameter.
- Use PKCE.
- Stop callback server immediately after completion.
- Never serve provider tokens in a browser response.

## Explicit rejection of cookie reuse

Do not use libraries such as browser-cookie readers for provider auth. Even for a user's own machine, this crosses a security boundary and creates an attractive credential-exfiltration path.

## Commands

```bash
ct auth login google personal
ct auth login microsoft work --device-code
ct auth status
ct auth logout google:personal
```
