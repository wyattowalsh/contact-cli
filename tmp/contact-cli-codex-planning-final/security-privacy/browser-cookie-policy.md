# Browser Cookie Policy

## Policy

Contact CLI must never access browser cookies for provider authentication.

Prohibited actions:

- Reading browser cookie SQLite databases.
- Decrypting browser cookie stores.
- Copying cookies from Chrome, Safari, Firefox, Edge, Brave, Arc, or other browsers.
- Replaying service cookies into HTTP clients.
- Using browser cookies to scrape provider web UIs.
- Asking users to paste cookies.

## Allowed browser use

Allowed:

- Opening the user's system browser to a provider OAuth URL.
- Using loopback redirect or device code flow.
- Letting the browser use its own cookies internally for SSO.
- Receiving only OAuth authorization code, device completion, or provider tokens through the approved flow.

## Rationale

Cookie reuse collapses the boundary between the browser and CLI. It creates a credential-exfiltration risk, makes provider behavior brittle, and can violate provider terms or security expectations.

## Implementation guardrails

- Do not add dependencies whose purpose is browser cookie extraction.
- Add a dependency review check for names like `browser-cookie`, `browser_cookie3`, and cookie-decryption helpers.
- Add tests asserting auth modules do not import cookie-reader packages.
- Document this in release notes and help text.
