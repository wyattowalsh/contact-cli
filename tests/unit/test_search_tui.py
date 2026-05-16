from __future__ import annotations

from contact_cli.db import ContactStore
from contact_cli.dedupe import ContactRecord, generate_candidates
from contact_cli.search import search_contacts
from contact_cli.tui import candidate_summary


def test_search_wrapper_uses_local_store(tmp_path) -> None:
    store = ContactStore(tmp_path / "contacts.sqlite3")
    store.initialize()
    contact = store.create_contact(display_name="Grace Hopper", email="grace@example.test")

    assert search_contacts(store, "grace") == [contact]


def test_tui_candidate_summary_is_display_only() -> None:
    candidates = generate_candidates(
        [
            ContactRecord("1", "Ada Lovelace", ("ada@example.test",), ("+1 555 111 2222",)),
            ContactRecord("2", "Ada Byron", ("ada@example.test",), ("+1 555 111 2222",)),
        ]
    )

    summary = candidate_summary(candidates[0])

    assert "1 <> 2" in summary
    assert "score=" in summary
    assert "reasons=" in summary
