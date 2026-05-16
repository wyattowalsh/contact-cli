# User Workflows

## First run

```bash
ct init
ct doctor
ct import ~/Downloads/contacts.vcf --source old-phone
ct search "mom"
```

Expected behavior:

- Create config and data directories through `platformdirs`.
- Create SQLite DB and migrations table.
- Run local validation.
- Import raw vCards before canonicalizing.

## Safe Google sync setup

```bash
ct source add google personal --mode read-only
ct sync plan google:personal
ct sync run google:personal --dry-run
ct sync run google:personal
```

Expected behavior:

- Open system browser for OAuth.
- Store refresh token in OS keychain.
- Pull all contacts and store raw records.
- Do not write to Google in read-only mode.

## Dedupe cleanup

```bash
ct dedupe scan
ct dedupe candidates --json
ct dedupe review
```

Expected behavior:

- Exact matches are marked high confidence.
- Ambiguous candidates require review.
- Every merge decision records field provenance and undo metadata.

## Publishing a curated address book

```bash
ct view create holiday-cards --query "tag:family OR tag:close-friend"
ct source add carddav icloud --mode publish
ct publish --to carddav:icloud --view holiday-cards --dry-run
ct publish --to carddav:icloud --view holiday-cards
```

Expected behavior:

- Publish mode pushes only selected canonical contacts.
- The CLI does not infer that iCloud is authoritative.
- Existing iCloud records are matched by provider ID, UID, email, and phone before creating duplicates.
