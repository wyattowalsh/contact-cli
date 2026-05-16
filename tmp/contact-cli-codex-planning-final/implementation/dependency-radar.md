# Dependency Radar

## Runtime defaults

| Package | Purpose | Status |
|---|---|---|
| `typer` | CLI framework | default |
| `rich` | terminal output | default |
| `pydantic` | validation/domain models | default |
| `pydantic-settings` | settings | default |
| `sqlmodel` | DB models | default |
| `sqlalchemy` | DB toolkit | transitive/direct |
| `alembic` | migrations | default |
| `platformdirs` | config/data paths | default |
| `keyring` | OS secrets | default |
| `httpx` | HTTP client | default |
| `tenacity` | retries | default |
| `loguru` | logging | default |
| `phonenumbers` | phone normalization | default |
| `email-validator` | email validation | default |
| `rapidfuzz` | fuzzy matching | default |

## Provider extras

| Extra | Packages | Notes |
|---|---|---|
| `google` | google auth/client packages | Confirm scopes and app verification. |
| `microsoft` | `msal` | Token cache and device flow. |
| `carddav` | `lxml`, vCard parser | Prefer preserving raw payloads. |
| `tui` | `textual` | Optional. |
| `dedupe` | `dedupe` | Check Python 3.13 wheels/build. |
| `splink` | `splink`, `duckdb` | Optional larger-scale linkage. |
| `encryption` | SQLCipher binding | Platform-specific packaging risk. |
| `native` | helper IPC deps | Native binaries likely separate. |

## Dependency review checklist

Before adding a dependency:

1. Is it necessary for current milestone?
2. Is it actively maintained?
3. Does it support Python 3.13?
4. Does it have native extensions?
5. Does it handle secrets or PII?
6. Can it preserve unknown fields?
7. Is there a simpler stdlib or existing dependency path?
8. Does it conflict with the browser cookie policy?

## Prohibited dependency class

Do not add browser cookie extraction libraries.
