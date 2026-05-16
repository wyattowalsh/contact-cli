"""Local redaction helpers for logs, audit events, and support bundles."""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any

SENSITIVE_KEYWORDS = (
    "access_token",
    "auth",
    "authorization",
    "cookie",
    "id_token",
    "password",
    "refresh_token",
    "secret",
    "session",
    "token",
)


def redact_secret(value: object) -> str:
    """Fully redact secret material without preserving suffixes or other replayable fragments."""
    _ = value
    return "[REDACTED]"


def redact_email(value: str) -> str:
    """Redact the local part of an email while preserving non-sensitive domain context."""
    normalized = value.strip()
    if "@" not in normalized:
        return "[REDACTED_EMAIL]"
    _local, domain = normalized.rsplit("@", 1)
    return f"[REDACTED]@{domain.casefold()}"


def is_sensitive_key(key: str) -> bool:
    """Return whether a mapping key should be redacted as a secret-bearing field."""
    folded = key.casefold()
    return any(keyword in folded for keyword in SENSITIVE_KEYWORDS)


def redact_mapping(values: Mapping[str, Any]) -> dict[str, Any]:
    """Return a shallow redacted copy of a mapping."""
    redacted: dict[str, Any] = {}
    for key, value in values.items():
        if is_sensitive_key(key):
            redacted[key] = redact_secret(value)
        elif isinstance(value, str) and "@" in value:
            redacted[key] = redact_email(value)
        else:
            redacted[key] = value
    return redacted
