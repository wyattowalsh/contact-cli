from __future__ import annotations

import asyncio
from pathlib import Path

import pytest

from contact_cli.providers import (
    CardDavFixtureProvider,
    CursorExpired,
    FakeContactProvider,
    GoogleFixtureProvider,
    MicrosoftFixtureProvider,
    OutboxOperation,
    OutboxOperationType,
    ProviderWriteDisabled,
    RawContactRecord,
    SourceMode,
    SyncCursor,
)
from contact_cli.sync import InMemoryRawRecordRepository, SyncPlanner, SyncRisk, pull_and_store

FIXTURES = Path(__file__).parents[1] / "fixtures" / "providers"


def run_async[T](value):
    return asyncio.run(value)


def test_fake_provider_pull_is_stored_before_planning() -> None:
    record = RawContactRecord.from_payload(
        remote_id="fake-1",
        remote_version="v1",
        raw_payload={"name": "Fixture Person"},
        raw_payload_type="application/json",
    )
    provider = FakeContactProvider(records=(record,))
    book = run_async(provider.discover())[0]
    repository = InMemoryRawRecordRepository()

    summary = run_async(pull_and_store(provider, book, repository))

    assert summary.stored_records == 1
    assert summary.stored_deletions == 0
    assert repository.batches[0].records[0].content_hash.startswith("sha256:")


def test_dry_run_plan_counts_outbox_items_without_writes() -> None:
    record = RawContactRecord.from_payload(
        remote_id="fake-1",
        remote_version="v1",
        raw_payload={"name": "Fixture Person"},
        raw_payload_type="application/json",
    )
    provider = FakeContactProvider(records=(record,))
    book = run_async(provider.discover())[0]
    batch = run_async(provider.pull_full(book))
    outbox_item = OutboxOperation.create(
        operation_id="op-1",
        source_account_id=provider.source_account_id,
        address_book_id=book.address_book_id,
        operation_type=OutboxOperationType.UPDATE,
        canonical_person_id="person-1",
        field_patch={"emails": [{"value": "new@example.test"}]},
        source_version="v1",
        reason="fixture dry-run",
        remote_id="fake-1",
    )

    plan = SyncPlanner().create_plan(
        provider=provider,
        mode=SourceMode.BIDIRECTIONAL,
        pull_batch=batch,
        outbox=(outbox_item,),
    )

    assert plan.dry_run is True
    assert plan.remote_changes == 1
    assert plan.outbound_updates == 1
    assert plan.outbound_total == 1
    assert plan.risk == SyncRisk.MEDIUM
    assert plan.requires_confirmation is True
    assert outbox_item.idempotency_key.startswith("sha256:")


def test_provider_push_is_disabled_by_default() -> None:
    provider = FakeContactProvider()
    plan = run_async(provider.plan_push(()))

    with pytest.raises(ProviderWriteDisabled):
        run_async(provider.push(plan))


@pytest.mark.parametrize(
    ("provider_factory", "fixture_name", "expected_provider", "expected_payload_type"),
    [
        (
            GoogleFixtureProvider,
            "google_people.json",
            "google",
            "application/vnd.google.people+json",
        ),
        (
            MicrosoftFixtureProvider,
            "microsoft_graph.json",
            "microsoft",
            "application/vnd.microsoft.graph.contact+json",
        ),
        (CardDavFixtureProvider, "carddav.json", "carddav", "text/vcard"),
    ],
)
def test_read_only_fixture_adapters_load_sanitized_local_fixtures(
    provider_factory,
    fixture_name: str,
    expected_provider: str,
    expected_payload_type: str,
) -> None:
    provider = provider_factory(fixture_path=FIXTURES / fixture_name)
    books = run_async(provider.discover())
    batch = run_async(provider.pull_full(books[0]))

    assert provider.provider == expected_provider
    assert provider.capabilities.can_read is True
    assert provider.capabilities.can_create is False
    assert provider.capabilities.can_update is False
    assert provider.capabilities.can_delete is False
    assert len(batch.records) == 1
    assert batch.records[0].raw_payload_type == expected_payload_type
    assert batch.records[0].content_hash.startswith("sha256:")


def test_fixture_delta_and_cursor_expiration_are_modeled_without_network() -> None:
    provider = GoogleFixtureProvider(fixture_path=FIXTURES / "google_people.json")
    book = run_async(provider.discover())[0]

    delta = run_async(provider.pull_delta(book, SyncCursor("google-full-token-1")))

    assert delta.new_cursor is not None
    assert delta.new_cursor.value == "google-delta-token-2"
    assert len(delta.records) == 1
    assert len(delta.deletions) == 1

    with pytest.raises(CursorExpired):
        run_async(provider.pull_delta(book, SyncCursor("expired-token")))
