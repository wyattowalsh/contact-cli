from __future__ import annotations

from datetime import UTC, datetime

import pytest

from contact_cli.audit import AuditEvent
from contact_cli.dedupe import (
    ContactRecord,
    ReviewDecision,
    blocking_keys,
    build_merge_preview,
    build_undo_record,
    generate_candidates,
    recommended_decision,
    record_review,
    score_pair,
)
from contact_cli.security import (
    CookieDependencyError,
    assert_no_cookie_dependencies,
    is_cookie_dependency,
    redact_email,
    redact_mapping,
)


def test_blocking_scoring_and_candidates_are_deterministic() -> None:
    ada_a = ContactRecord(
        contact_id="a",
        display_name="Ada Lovelace",
        emails=("Ada@Example.com",),
        phones=("+1 (415) 555-0100",),
        organization="Analytical Engines",
    )
    ada_b = ContactRecord(
        contact_id="b",
        display_name="Ada L Lovelace",
        emails=("ada@example.com",),
        phones=("415.555.0100",),
        organization="Analytical Engine",
    )
    grace = ContactRecord(
        contact_id="c",
        display_name="Grace Hopper",
        emails=("grace@example.net",),
    )

    assert "email:ada@example.com" in blocking_keys(ada_a)
    score = score_pair(ada_a, ada_b)
    assert score.score >= 0.9
    assert score.reasons == (
        "exact_email",
        "phone_suffix",
        "name_exact_or_near",
        "organization_similar",
    )

    candidates = generate_candidates([grace, ada_b, ada_a])
    assert [candidate.left_id for candidate in candidates] == ["a"]
    assert [candidate.right_id for candidate in candidates] == ["b"]
    assert candidates[0].blocking_keys == (
        "email:ada@example.com",
        "email_domain_prefix:ada@example.com",
        "name:a:lovelace",
        "phone_last7:5550100",
    )


def test_review_decisions_and_merge_preview_are_reversible() -> None:
    primary = ContactRecord(contact_id="a", display_name="Ada", emails=("ada@example.com",))
    secondary = ContactRecord(
        contact_id="b",
        display_name="Ada Lovelace",
        emails=("ada@example.com", "ada@work.example"),
        phones=("4155550100",),
        fields={"birthday": "1815-12-10"},
    )
    candidate = generate_candidates([primary, secondary])[0]

    assert recommended_decision(candidate) is ReviewDecision.NEEDS_REVIEW
    resolution = record_review(candidate, ReviewDecision.MERGE, reviewer="operator")
    assert resolution.decision is ReviewDecision.MERGE

    preview = build_merge_preview(primary, secondary)
    assert [change.field for change in preview.changes] == ["emails", "phones", "fields"]
    assert preview.conflicts == ("display_name",)

    undo = build_undo_record(primary, secondary, preview)
    assert undo.primary_before == primary
    assert undo.secondary_before == secondary


def test_redaction_cookie_denylist_and_audit_event() -> None:
    assert redact_email("Ada@Example.COM") == "[REDACTED]@example.com"
    assert redact_mapping({"access_token": "abcdef", "email": "ada@example.com"}) == {
        "access_token": "[REDACTED]",
        "email": "[REDACTED]@example.com",
    }

    assert is_cookie_dependency("browser-cookie3>=0.20") is True
    assert_no_cookie_dependencies(["typer", "rich"])
    with pytest.raises(CookieDependencyError):
        assert_no_cookie_dependencies(["pycookiecheat==0.8"])

    event = AuditEvent(
        event_type="dedupe.review",
        actor="operator",
        target_id="candidate:a:b",
        details={"email": "ada@example.com", "cookie": "never-store"},
        occurred_at=datetime(2026, 1, 2, 3, 4, 5, tzinfo=UTC),
    )
    assert event.to_dict() == {
        "event_type": "dedupe.review",
        "actor": "operator",
        "target_id": "candidate:a:b",
        "details": {"email": "[REDACTED]@example.com", "cookie": "[REDACTED]"},
        "occurred_at": "2026-01-02T03:04:05+00:00",
    }
