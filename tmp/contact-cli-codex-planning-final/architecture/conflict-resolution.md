# Conflict Resolution

## Conflict definition

A conflict exists when the same semantic field was changed both locally and remotely since the last common source version, and the changes cannot be merged safely.

## Field-level merge first

Do not treat the entire contact as conflicted when fields differ independently.

Example:

```text
local changed note
remote changed phone
same email unchanged
=> auto-merge
```

Conflict example:

```text
local changed primary email from a@x.com to b@x.com
remote changed primary email from a@x.com to c@x.com
=> conflict review
```

## Three-way merge inputs

- Base: last raw source version that produced current canonical field.
- Local: current canonical value.
- Remote: newest pulled provider value.

## Resolution options

| Option | Meaning |
|---|---|
| keep local | Preserve canonical value and queue remote update if source mode allows. |
| accept remote | Replace canonical value with provider value. |
| keep both | Preserve both values with labels or priorities. |
| edit manually | User edits final canonical field. |
| ignore source | Suppress future suggestions from this source for this field. |

## Conflict queue

```bash
ct conflicts list
ct conflicts show conflict_123
ct conflicts resolve conflict_123 --keep-local
ct conflicts resolve conflict_123 --accept-remote
ct conflicts resolve conflict_123 --keep-both
```

## Audit requirements

Every conflict resolution records:

- Conflict id.
- Source account and address book.
- Base, local, and remote versions.
- User decision.
- Timestamp.
- Optional reason.
- Resulting canonical field provenance.
