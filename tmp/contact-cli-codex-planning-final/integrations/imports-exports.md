# Imports and Exports

## vCard

Commands:

```bash
ct import contacts.vcf --source phone-backup
ct export --format vcard --all > contacts.vcf
```

Requirements:

- Preserve raw vCard.
- Parse known fields into canonical facts.
- Keep unknown extensions.
- Support multi-card files.
- Quarantine malformed cards.

## CSV

Commands:

```bash
ct import contacts.csv --map mapping.toml
ct export --format csv --view investors > investors.csv
```

Mapping example:

```toml
[name]
display = "Full Name"
given = "First Name"
family = "Last Name"

[email]
work = "Work Email"
personal = "Personal Email"

[phone]
mobile = "Mobile Phone"
```

## JSContact JSON

Commands:

```bash
ct export --format jscontact --all
ct import contacts.jscontact.json
```

JSContact import should initially be conservative and clearly label unsupported fields.

## Parquet export

Parquet is useful for analytics and archival inspection, but should be P2.

```bash
ct export --format parquet --include-history
```

## Redacted support bundle

```bash
ct export support-bundle --redact --include logs,config,schema
```

Redact by default:

- Names unless needed and explicitly allowed.
- Emails.
- Phones.
- Addresses.
- Notes.
- Raw payloads.
- Tokens and auth refs.
