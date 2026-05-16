# integrations/AGENTS.md

Use this directory for auth and provider integrations.

Always read:

1. `auth-policy.md`
2. `browser-assisted-oauth.md`
3. `provider-capability-matrix.md`
4. `architecture/provider-adapter-contract.md`
5. `architecture/sync-engine.md`

Then read the provider-specific doc.

Never implement browser cookie extraction. If a provider lacks a safe API or protocol, mark it unsupported or build an explicit native permission helper.
