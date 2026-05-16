# Non-goals

## V1 non-goals

- Browser cookie extraction or web UI scraping.
- Team CRM, shared permissions, or sales pipeline automation.
- Contact enrichment through people-search data brokers.
- Social graph scraping.
- Silent auto-merge for ambiguous duplicate clusters.
- AI-generated personal facts without explicit user confirmation.
- Cloud-hosted service as the default mode.
- Direct writes to OS contacts before native helpers and permissions are stable.
- Supporting every custom provider field in the first release.

## Design anti-goals

- One giant `contacts` table that loses source identity.
- Provider writes without etags/change keys/version checks.
- Sync state hidden in provider adapters.
- Destructive commands without preview.
- Search that only matches exact full names.
- Dedupe that cannot explain why two records match.
