# Dedupe and Entity Resolution

## Staged design

### Stage 1: deterministic matching

Auto-link only when high-confidence identifiers match:

- Same normalized email.
- Same E.164 phone.
- Same provider identity record.
- Same verified profile URL.

Even exact email matching should be careful with shared emails, role accounts, and organizations.

### Stage 2: candidate blocking

Blocking keys:

- Email domain plus name token.
- Phone country plus last four digits.
- First initial plus surname phonetic key.
- Organization normalized name plus surname.
- City plus surname.
- Provider group plus name token.

### Stage 3: scoring

Use RapidFuzz for early scoring:

- Name similarity.
- Email local-part similarity.
- Organization overlap.
- Phone match.
- Address similarity.
- Birthday match.
- Relationship or group overlap.

### Stage 4: optional ML/probabilistic backends

- `dedupe`: active learning on structured data.
- Splink: probabilistic linkage, useful for larger datasets and explainability.

## Candidate decision thresholds

Suggested defaults:

| Score | Action |
|---:|---|
| >= 0.98 | Auto-merge only if deterministic exact identifier supports it. |
| 0.85 to 0.98 | Human review. |
| 0.65 to 0.85 | Low-priority review queue. |
| < 0.65 | Do not show by default. |

## Evidence object

Each candidate stores evidence:

```json
{
  "rules": ["same_email", "name_similarity"],
  "scores": {
    "name": 0.94,
    "email": 1.0,
    "organization": 0.71
  },
  "blocking_keys": ["email:example.com", "name:a_lovelace"],
  "explanation": "Same normalized email and very similar display name"
}
```

## Merge safety

Do not auto-merge when:

- Names strongly disagree and no exact identity matches.
- Emails are role/shared emails such as info@, support@, hr@.
- Phone number is a known business main line.
- Records are from different people at the same organization.
- There are conflicting birthdays.
- The candidate was previously rejected.
