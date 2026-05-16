"""Deterministic blocking keys for dedupe candidate generation."""

from __future__ import annotations

import re

from contact_cli.dedupe.models import ContactRecord

_NON_DIGIT = re.compile(r"\D+")
_NON_WORD = re.compile(r"[^a-z0-9]+")


def normalize_email(email: str) -> str:
    """Normalize an email address for deterministic local comparisons."""
    return email.strip().casefold()


def normalize_phone(phone: str) -> str:
    """Normalize a phone number to digits only."""
    return _NON_DIGIT.sub("", phone)


def normalize_name(name: str) -> str:
    """Normalize a display name to lowercase alphanumeric tokens."""
    return _NON_WORD.sub(" ", name.casefold()).strip()


def blocking_keys(record: ContactRecord) -> frozenset[str]:
    """Return stable blocking keys for one contact record.

    Keys are intentionally simple and explainable: exact email, email domain plus local prefix,
    phone suffix, and a conservative first-initial/last-name key.
    """
    keys: set[str] = set()

    for email in record.emails:
        normalized = normalize_email(email)
        if not normalized or "@" not in normalized:
            continue
        local, domain = normalized.rsplit("@", 1)
        keys.add(f"email:{normalized}")
        if local and domain:
            keys.add(f"email_domain_prefix:{local[:3]}@{domain}")

    for phone in record.phones:
        digits = normalize_phone(phone)
        if len(digits) >= 7:
            keys.add(f"phone_last7:{digits[-7:]}")

    tokens = normalize_name(record.display_name).split()
    if len(tokens) >= 2:
        keys.add(f"name:{tokens[0][0]}:{tokens[-1]}")
    elif tokens and record.organization:
        keys.add(f"name_org:{tokens[0]}:{normalize_name(record.organization)}")

    return frozenset(keys)
