# Provider Capability Matrix

| Provider | Primary path | Read | Write | Delta | Concurrency marker | Notes |
|---|---|---:|---:|---:|---|---|
| Google Contacts | People API | yes | yes | sync token | etag | Sequential mutates recommended. |
| Google Other Contacts | People API | yes | promote/copy | sync token | resource metadata | Treat separately from My Contacts. |
| Microsoft Outlook/M365 | Microsoft Graph | yes | yes | deltaLink | changeKey/etag semantics | Persist full deltaLink. |
| iCloud Contacts | CardDAV | yes | yes | sync-token or ETag scan | ETag | Use app-specific password or supported Apple auth. |
| Generic CardDAV | CardDAV | yes | yes | sync-token or ETag scan | ETag | Discovery varies by server. |
| macOS Contacts | Swift helper | yes | optional | change history | native ids/tokens | Default shadow mode. |
| Windows ContactStore | WinRT helper | yes | optional | change tracker | native ids/tokens | May require packaged app capabilities. |
| Outlook classic/PST | COM helper | yes | optional | best-effort scan | EntryID/change info | Fallback only, Windows/classic Outlook. |
| vCard file | importer/exporter | yes | export | no | file hash | Offline import/export. |
| CSV file | importer/exporter | yes | export | no | file hash | Requires mapping. |
