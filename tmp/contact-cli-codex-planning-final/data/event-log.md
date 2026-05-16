# Event Log

## Purpose

The event log provides a durable timeline for audit, undo, support, and replay.

## Event structure

```text
event_id
occurred_at
actor
event_type
entity_ref
source_ref
summary
details_json
redaction_class
```

## Event classes

| Class | Examples | Retention |
|---|---|---|
| local mutation | contact create, note edit | permanent unless user purges |
| sync | pull, normalize, push, cursor update | permanent by default |
| security | auth success, token revoked | permanent redacted |
| export | vCard export, redacted support bundle | permanent summary |
| maintenance | migration, backup, index rebuild | permanent |

## Undo support

Undo is not automatic for every event. For supported operations, store enough reverse patch data to restore prior state.

Supported early:

- Merge undo.
- Local contact delete restore.
- Local field edit restore.

Not automatically supported early:

- Remote provider delete after provider has permanently deleted data.
- Provider-specific fields not preserved in canonical layer, unless raw record can be re-published.
