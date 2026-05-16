# Provider Matrix

| Source | Primary path | P0 mode | Delta/checkpoint | Write concurrency |
|---|---|---|---|---|
| Google Contacts | People API | Read-only -> bidirectional | `nextSyncToken` | `person.metadata.sources.etag` |
| Google Other Contacts | People API otherContacts | Read-only | sync token where supported | Promote/copy only by explicit command |
| Microsoft Outlook/M365 | Microsoft Graph | Read-only -> bidirectional | `@odata.deltaLink` | `changeKey` and conditional patterns where available |
| iCloud Contacts | CardDAV | Read-only -> bidirectional | WebDAV sync-token or ETag scan | href + ETag |
| Generic CardDAV | CardDAV | Read-only -> bidirectional | sync-token or ETag scan | href + ETag |
| macOS Contacts | Swift helper | Shadow/read-only first | change history token | Contacts.framework save request |
| Windows Contacts | WinRT/MSIX helper | Shadow/read-only first | ContactStore change tracker | ContactStore APIs |
| Classic Outlook desktop | COM helper | Read-only fallback | best-effort full scan | Outlook item metadata |
| Files | vCard/CSV/JSONL | Import/export | content hash | none |

## Source modes

- `read-only`: ingest only.
- `bidirectional`: pull and push approved changes.
- `publish`: push selected canonical contacts into this source.
- `authoritative`: source wins for selected fields.
- `shadow`: index only; do not dedupe or push unless explicitly promoted.
