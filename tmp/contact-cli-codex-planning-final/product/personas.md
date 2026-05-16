# Personas

## Developer power user

Needs scriptable lookup, export, import, and cleanup.

Typical commands:

```bash
ct search "alice github"
ct export --format json --tag hiring | jq .
ct import contacts.csv --map mapping.toml
```

## Founder/operator

Needs reminders, notes, relationship context, and investor/customer lists.

Typical commands:

```bash
ct note add jane "Intro from Sam. Interested in Q3 pilot."
ct followups --stale 30d --tag investors
ct graph jane
```

## Privacy-conscious local-first user

Needs local control, minimal scopes, redacted exports, and no cloud enrichment.

Typical commands:

```bash
ct source add google personal --mode read-only
ct audit log --since 7d
ct export --redact --format json
```

## Migration user

Needs to move from Google to iCloud, Outlook to Fastmail, or many CSV/vCard archives to one canonical store.

Typical commands:

```bash
ct import old.vcf --source old-phone
ct source add carddav fastmail --mode publish
ct publish --to fastmail --group personal --dry-run
```
