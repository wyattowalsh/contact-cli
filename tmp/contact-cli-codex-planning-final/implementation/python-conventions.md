# Python Conventions

## Style

- Python 3.13+.
- `from __future__ import annotations` in Python modules.
- Strong typing on public functions.
- `StrEnum` for string enums.
- Pydantic models for external boundaries.
- SQLAlchemy models/tables for persistence.
- No global mutable provider clients.
- No raw `print` outside CLI rendering.

## Errors

Use domain-specific exceptions:

```python
class ContactCliError(Exception): ...
class ProviderAuthError(ContactCliError): ...
class ProviderConflictError(ContactCliError): ...
class SyncCursorExpiredError(ContactCliError): ...
class UnsafeMutationError(ContactCliError): ...
```

CLI catches these and renders human/JSON output.

## Async

- Provider HTTP adapters can be async.
- Database writes should be explicit and short.
- Do not hold DB write transaction across network calls.

## Testing

- Unit-test services without real providers.
- Mock HTTP with respx or pytest-httpx.
- Use Hypothesis for normalizers.
- Use freezegun/time-machine for timestamp behavior.
- Keep provider fixtures sanitized.
