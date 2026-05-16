# CLI Command Map

## Root

```bash
ct --help
ct doctor
ct version
ct init
```

## Sources

```bash
ct source list
ct source add google personal
ct source add microsoft work
ct source add carddav icloud
ct source add apple-local --mode shadow
ct source add windows-local --mode read-only
ct source show google:personal
ct source remove google:personal --dry-run
```

## Sync

```bash
ct sync plan --all
ct sync run --all --dry-run
ct sync run google:personal
ct sync status
ct sync log --source google:personal
ct sync repair --source google:personal --full-resync
```

## Contacts

```bash
ct add "Ada Lovelace" --email ada@example.com --tag research
ct show ada
ct edit ada
ct delete ada --dry-run
ct restore person_123
```

## Search and views

```bash
ct search "acme founder nyc"
ct search "@example.com" --json
ct view create investors --query "tag:investor"
ct view list
ct birthdays --next 30d
ct followups --stale 45d
```

## Dedupe

```bash
ct dedupe scan
ct dedupe candidates --min-score 0.82
ct dedupe review
ct merge person_123 person_456 --dry-run
ct merge undo merge_789
```

## Notes and relationships

```bash
ct note add ada "Met at conference"
ct relation add ada bob --type introduced_by
ct timeline ada
ct graph ada --depth 2
```

## Import/export

```bash
ct import contacts.vcf
ct import contacts.csv --map mapping.toml
ct export --format vcard --all
ct export --format jscontact --tag family
ct export --format parquet --include-history
ct export --redact --format json > support-bundle.json
```

## Machine output contract

Every read command that returns structured data should support:

```bash
--json
--format table|json|yaml
--limit N
--no-color
```

Every risky write should support:

```bash
--dry-run
--yes
--reason TEXT
--json
```
