# Windows Contacts Helper

## Position

Use an optional Windows helper for ContactStore. Do not assume pure Python can access all Windows People contacts safely or portably.

## Helper commands

```bash
ct-windows-contacts-helper authorize
ct-windows-contacts-helper lists --json
ct-windows-contacts-helper dump --list <id> --json
ct-windows-contacts-helper changes --since-token <token> --json
ct-windows-contacts-helper apply patch.json --dry-run
```

## Packaging

The helper may need package identity and contact capabilities depending on access level. Treat this as a separate artifact from the Python CLI.

## Default mode

`windows-local` defaults to read-only.

## Legacy `.contact` files

Treat legacy Windows Contacts files as import/export only:

```bash
ct import windows-contacts ~/Contacts
ct export windows-contacts ./out
```

## Outlook classic

Classic Outlook/PST is separate from Windows ContactStore. If implemented, use a Windows-only COM helper and label it fallback-only.
