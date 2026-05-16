# Storage and Indexing

## Default DB

SQLite is the default local store because it is portable, embedded, and adequate for personal contact graphs.

## File layout

```text
~/.config/ct/config.toml
~/.local/share/ct/ct.db
~/.local/share/ct/attachments/
~/.local/state/ct/logs/
```

Use platform-specific locations through `platformdirs`.

## SQLite mode

Recommended defaults:

```sql
PRAGMA journal_mode = WAL;
PRAGMA foreign_keys = ON;
PRAGMA busy_timeout = 5000;
```

WAL improves read/write concurrency for local CLI workloads.

## Search

Default search uses SQLite FTS5.

Index documents should include:

- Full names.
- Nicknames.
- Emails.
- Phones.
- Organizations.
- Titles.
- Tags.
- Notes, with lower weight.
- Provider source labels.

Do not index secrets or raw OAuth/provider payloads.

## Attachment storage

Photos and attachments are not first-class in M0-M3. When implemented:

- Store content-addressed blobs under `attachments/`.
- Store metadata and hash in DB.
- Respect provider-specific photo constraints.
- Redact attachments by default in support bundles.

## Optional encryption

Optional SQLCipher support can be offered as an install extra, but the default should be standard SQLite plus OS file permissions and keychain-stored provider tokens.

Reason: SQLCipher packaging can be platform-specific and should not block the base CLI.
