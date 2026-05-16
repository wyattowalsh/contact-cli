# Codex Prompt Playbooks

## Bootstrap prompt

```text
Read AGENTS.md, implementation/AGENTS.md, implementation/stack.md, implementation/package-layout.md, and codex/tasks/001-bootstrap-cli.md. Implement task 001 only. Use uv, Typer, Rich, Pydantic v2, Ruff, ty, and pytest. Do not add provider sync or browser cookie code.
```

## Schema prompt

```text
Read AGENTS.md, data/AGENTS.md, data/schema.md, data/indexes.md, data/migrations.md, architecture/system-architecture.md, and codex/tasks/002-local-store.md. Implement the local schema and migrations only. Do not add remote provider code.
```

## Google connector prompt

```text
Read AGENTS.md, integrations/AGENTS.md, integrations/auth-policy.md, integrations/browser-assisted-oauth.md, integrations/google-people-api.md, architecture/provider-adapter-contract.md, architecture/sync-engine.md, data/sync-state.md, and codex/tasks/003-google-connector.md. Implement read-only Google sync first. Do not implement writes until M8.
```

## Review prompt

```text
Apply the review checklist in codex/review-checklist.md to the current diff. Report strengths, findings with evidence, risk level, and validation results. Do not fix findings unless explicitly requested.
```
