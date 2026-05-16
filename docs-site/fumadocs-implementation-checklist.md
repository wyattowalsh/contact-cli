# Fumadocs implementation checklist constraints

Use this checklist only after `TASKGRAPH.yaml` unblocks the docs-site task. During the constraints phase, every item below is a gate, not an implementation instruction.

## Before creating an app

- Confirm the docs-site task is unblocked and assigned.
- Re-read `AGENTS.md`, `TASKGRAPH.yaml`, and this constraints packet.
- Confirm no worker owns overlapping docs-site implementation files.
- Confirm the root `README.md` and CLI help agree on implemented commands.
- Confirm provider-write docs still say writes are disabled unless the provider-write wave has completed.

## App creation gates

- Add packages only in the explicit implementation task, not while writing constraints.
- Prefer static generation and local content over remote runtime dependencies.
- Keep docs unversioned unless the task explicitly approves versioning governance.
- Keep search local/static unless a privacy review approves a hosted search service.
- Include tests that fail if docs claim unavailable CLI commands are runnable.

## Pre-merge validation for a future implementation

- Run Python validation for CLI command/source changes.
- Run web formatting, linting, typechecking, and build commands introduced by the docs-site app.
- Verify no docs-site files add telemetry, cookies, or provider-write enablement.
- Verify static export works without provider credentials, network access, or cookie state.
