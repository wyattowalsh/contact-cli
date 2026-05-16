"""Provider contracts and read-only fixture adapters."""

from contact_cli.providers.base import (
    AddressBookRef,
    ContactProvider,
    CursorExpired,
    OutboxOperation,
    OutboxOperationType,
    ProviderCapabilities,
    ProviderWriteDisabled,
    PullBatch,
    PullDeletion,
    PushPlan,
    PushResult,
    RawContactRecord,
    RawRecordRepository,
    ReadOnlyProviderBase,
    SourceMode,
    SyncCursor,
)
from contact_cli.providers.fake import FakeContactProvider
from contact_cli.providers.fixtures import (
    CardDavFixtureProvider,
    FixtureProvider,
    GoogleFixtureProvider,
    MicrosoftFixtureProvider,
)

__all__ = [
    "AddressBookRef",
    "CardDavFixtureProvider",
    "ContactProvider",
    "CursorExpired",
    "FakeContactProvider",
    "FixtureProvider",
    "GoogleFixtureProvider",
    "MicrosoftFixtureProvider",
    "OutboxOperation",
    "OutboxOperationType",
    "ProviderCapabilities",
    "ProviderWriteDisabled",
    "PullBatch",
    "PullDeletion",
    "PushPlan",
    "PushResult",
    "RawContactRecord",
    "RawRecordRepository",
    "ReadOnlyProviderBase",
    "SourceMode",
    "SyncCursor",
]
