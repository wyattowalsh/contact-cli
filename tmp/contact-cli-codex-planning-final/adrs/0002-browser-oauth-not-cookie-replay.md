# ADR 0002: Browser OAuth, not cookie replay

Status: accepted

## Decision

Use the browser as an external OAuth user-agent by default. Do not read or replay browser cookies.

## Rationale

This preserves SSO usability without crossing the browser security boundary.

## Consequences

- Auth modules implement OAuth/device/app-password/native permission flows.
- Cookie-reader dependencies are prohibited.
- Provider web scraping is not a sync strategy.
