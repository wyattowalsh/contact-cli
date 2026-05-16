# macOS Contacts Helper

## Position

Use an optional signed Swift helper for the local macOS Contacts app. The cross-platform Python CLI should not directly depend on macOS frameworks.

## Why helper

- Contacts.framework requires native permissions.
- macOS account containers can include iCloud, Google, Exchange, CardDAV, and local contacts.
- A helper makes OS permissions explicit and keeps Python portable.

## Helper commands

```bash
ct-macos-contacts-helper authorize
ct-macos-contacts-helper containers --json
ct-macos-contacts-helper dump --container <id> --json
ct-macos-contacts-helper changes --since-token <token> --json
ct-macos-contacts-helper apply patch.json --dry-run
```

## Default mode

`apple-local` should default to shadow mode.

Reason: if Google, Exchange, or iCloud accounts are also configured through first-class connectors, reading macOS Contacts can duplicate the same records.

## Container handling

- Show containers and account names.
- Allow include/exclude rules.
- Skip containers already covered by configured cloud connectors unless user overrides.

## Write support

Write support is P2 and requires extra review. For early releases, read-only or shadow mode is safer.
