# Overview

Contact CLI is a local-first contacts and relationship graph CLI.

It solves four recurring failures in contact tools:

1. Provider lock-in.
2. Unsafe merges and invisible data loss.
3. Weak search and weak relationship context.
4. No provenance, auditability, or recovery path.

## Product thesis

Contacts are not one mutable row. They are a graph of people, organizations, identifiers, contact points, notes, interactions, and provider-specific records.

Contact CLI keeps three layers separate:

```text
raw provider records -> normalized source facts -> canonical person graph
```

The raw layer preserves what providers sent. The normalized layer converts provider-specific payloads into comparable facts. The canonical layer stores the user's current view of each person.

## Non-negotiables

- Local-first by default.
- Official APIs and open protocols where available.
- No browser cookie extraction.
- No silent destructive writes.
- No silent ambiguous dedupe merges.
- No lost provider provenance.
- No provider adapter reaching directly into canonical storage internals.

## Target users

- Developers who want a scriptable address book.
- Founders/operators who need a personal CRM without SaaS lock-in.
- Power users with contacts split across Google, iCloud, Outlook, CardDAV, macOS, Windows, CSV, and vCard exports.
- Privacy-conscious users who want auditability and local control.

## Primary workflows

```bash
ct init
ct source add google personal
ct source add microsoft work
ct source add carddav icloud
ct sync plan --all
ct sync run --all --dry-run
ct dedupe scan
ct dedupe review
ct search "acme founder"
ct show ada
ct note add ada "Met at NYC AI meetup."
ct export --format vcard --tag investors
```

## Implementation posture

Build the reliable kernel first:

1. Local schema and search.
2. Raw records and provenance.
3. Sync planning without writes.
4. Provider reads.
5. Dedupe review.
6. Provider writes.
7. Native helpers and advanced integrations.
