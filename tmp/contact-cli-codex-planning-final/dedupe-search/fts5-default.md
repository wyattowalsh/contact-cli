# SQLite FTS5 Default Search

## Why FTS5

FTS5 is embedded, fast enough for personal contact collections, and avoids operating a separate search server.

## Search document shape

One FTS row per person:

```text
person_id
display_name
names
organizations
contact_points
tags
notes
source_labels
```

## Rebuild command

```bash
ct search rebuild
```

## Query parser

Implement a small query parser for structured filters:

```text
org:acme
tag:family
email:example.com
phone:+1212
source:google
```

Everything else becomes FTS terms.

## Fallback

If SQLite is built without FTS5 in an unusual environment, fall back to simple indexed `LIKE` and warn through `ct doctor`.
