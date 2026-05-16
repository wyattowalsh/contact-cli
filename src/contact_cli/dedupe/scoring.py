"""Deterministic duplicate scoring using only the Python standard library."""

from __future__ import annotations

from difflib import SequenceMatcher

from contact_cli.dedupe.blocking import normalize_email, normalize_name, normalize_phone
from contact_cli.dedupe.models import ContactRecord, DedupeScore


def _ratio(left: str, right: str) -> float:
    if not left or not right:
        return 0.0
    return SequenceMatcher(a=left, b=right, autojunk=False).ratio()


def score_pair(left: ContactRecord, right: ContactRecord) -> DedupeScore:
    """Score two local contact snapshots from 0.0 to 1.0 with deterministic reasons."""
    reasons: list[str] = []
    score = 0.0

    left_emails = {normalize_email(email) for email in left.emails if email.strip()}
    right_emails = {normalize_email(email) for email in right.emails if email.strip()}
    if left_emails & right_emails:
        score += 0.55
        reasons.append("exact_email")
    elif {email.rsplit("@", 1)[-1] for email in left_emails if "@" in email} & {
        email.rsplit("@", 1)[-1] for email in right_emails if "@" in email
    }:
        score += 0.12
        reasons.append("shared_email_domain")

    left_phones = {normalize_phone(phone) for phone in left.phones if normalize_phone(phone)}
    right_phones = {normalize_phone(phone) for phone in right.phones if normalize_phone(phone)}
    if left_phones & right_phones:
        score += 0.3
        reasons.append("exact_phone")
    elif {phone[-7:] for phone in left_phones if len(phone) >= 7} & {
        phone[-7:] for phone in right_phones if len(phone) >= 7
    }:
        score += 0.22
        reasons.append("phone_suffix")

    name_ratio = _ratio(normalize_name(left.display_name), normalize_name(right.display_name))
    if name_ratio >= 0.92:
        score += 0.25
        reasons.append("name_exact_or_near")
    elif name_ratio >= 0.74:
        score += 0.15
        reasons.append("name_similar")

    org_ratio = _ratio(normalize_name(left.organization), normalize_name(right.organization))
    if org_ratio >= 0.9:
        score += 0.08
        reasons.append("organization_similar")

    return DedupeScore(
        left_id=left.contact_id,
        right_id=right.contact_id,
        score=round(min(score, 1.0), 4),
        reasons=tuple(reasons),
    )
