# Contact CLI Codex Planning Pack

This is a progressively disclosed planning pack for building the ultimate local-first contacts management CLI as of mid-May 2026.

Working labels:

- Product label: **Contact CLI** until trademark and registry review is complete.
- Executable: **`ct`**.
- Python package: **`contact_cli`**.
- Distribution candidate: **`contact-cli`**.

The central design is a local-first canonical person graph backed by raw provider records, field provenance, reversible dedupe decisions, safe sync planning, and provider adapters.

## Critical auth decision

The CLI should open the user's browser by default for OAuth/OIDC sign-in, allowing the browser to use its own cookies for SSO. The CLI must **not** read, export, copy, decrypt, store, or replay browser cookies.

Safe default:

```text
Open browser -> user signs in -> OAuth authorization code/device flow -> CLI stores tokens in OS keyring
```

Rejected design:

```text
Read browser cookie database -> replay session cookies -> scrape contact web UIs
```

## Start here

1. `START_HERE.md`
2. `AGENTS.md`
3. `docs/00-overview.md`
4. `reviews/skill-audit.md`
5. `architecture/sync-engine.md`
6. `integrations/auth-policy.md`
7. `data/schema.sql`
8. `codex/tasks/001-bootstrap-cli.md`

## Progressive disclosure

| Need | Read |
|---|---|
| Project summary | `START_HERE.md` |
| Agent rules | `AGENTS.md` plus nearest nested `AGENTS.md` |
| Product | `product/prd.md` |
| Architecture | `architecture/00-system-overview.md` |
| Provider sync | `integrations/provider-matrix.md` |
| Data model | `data/00-data-model-overview.md` and `data/schema.sql` |
| Dedupe/search | `dedupe-search/dedupe-entity-resolution.md` |
| Pipeline reliability | `pipeline/00-sync-pipeline.md` |
| Security/privacy | `security-privacy/00-security-posture.md` |
| Implementation | `implementation/stack.md` and `implementation/package-layout.md` |
| Codex tasks | `codex/tasks/` |

## One-shot Codex prompt

```text
Read root AGENTS.md, docs/00-overview.md, implementation/AGENTS.md, implementation/stack.md, implementation/package-layout.md, and codex/tasks/001-bootstrap-cli.md. Implement only task 001. Do not implement provider sync. Do not add browser cookie extraction. Use uv, Typer, Rich, Pydantic v2, SQLModel, Alembic, Ruff, ty, and pytest conventions from this planning pack.
```

## Non-negotiables

- Pull before push.
- Store raw provider records before normalization.
- Preserve provider cursors, etags, change keys, and raw payload hashes.
- Use browser-assisted OAuth/device/app-password/native permission flows, never cookie replay.
- Make every destructive operation previewable, auditable, and reversible where technically possible.
- Default provider adapters to read-only until conflict handling and outbox writes are tested.
