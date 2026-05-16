# JSContact and vCard Mapping

## Position

Use vCard for interoperability and CardDAV. Use a JSContact-like internal JSON model for canonical exports and typed normalization.

## Why not raw vCard internally

Raw vCard is excellent for exchange but awkward as the only internal model because:

- Providers use different extensions.
- Multiplicity and preference rules are complex.
- JSON is easier for validation, diffing, audit logs, and scripting.

## Mapping principles

- Preserve all raw vCard properties.
- Map known properties into typed canonical facts.
- Store unknown properties in extension metadata.
- Export vCard with best-effort round-trip fidelity.
- Do not claim perfect lossless conversion unless tests prove it.

## Basic mapping

| Canonical | vCard | JSContact-like |
|---|---|---|
| display name | `FN` | `name.full` |
| structured name | `N` | `name.components` |
| nickname | `NICKNAME` | `nickNames` |
| email | `EMAIL` | `emails` |
| phone | `TEL` | `phones` |
| address | `ADR` | `addresses` |
| organization | `ORG` | `organizations` |
| title | `TITLE` | `titles` |
| note | `NOTE` | `notes` |
| birthday | `BDAY` | `anniversaries` |
| url | `URL` | `links` |
| uid | `UID` | `uid` |

## Test fixtures

Create fixtures for:

- vCard 3.0.
- vCard 4.0.
- Apple/iCloud x-properties.
- Google CardDAV vCards.
- Microsoft exported vCards.
- Multiple emails with preferences.
- Structured and unstructured addresses.
- Unicode names.
- Folded lines.
- Escaped separators.
