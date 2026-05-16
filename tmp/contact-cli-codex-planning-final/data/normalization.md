# Normalization

## Goals

Normalize enough to match, search, and sync safely. Do not over-normalize away provider detail.

## Email

- Trim whitespace.
- Lowercase domain.
- Preserve local part casing in display value.
- Store normalized email separately.
- Do not apply Gmail dot/plus normalization globally. That is provider-specific and can be wrong.

## Phone

- Use libphonenumber-compatible parsing through Python `phonenumbers`.
- Store display value and E.164 normalized value where possible.
- Keep country inference explicit.
- Quarantine ambiguous phones only if they are used for matching or publishing.

## Names

- Preserve display name.
- Store structured given/family/middle when provider supplies it.
- Do not overfit Western name assumptions.
- Keep locale and sort key when available.

## Addresses

- Preserve raw formatted address.
- Store structured fields when provider supplies them.
- Optional libpostal parsing belongs behind an extra.
- Do not require global address normalization for MVP.

## URLs and usernames

- Normalize URL scheme and host casing.
- Preserve original value.
- Extract domains for organization matching only when safe.

## Unknown fields

Provider-specific fields and unknown vCard x-properties should be preserved in raw payload and, where useful, in normalized extension metadata.
