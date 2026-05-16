# Contact CLI docs-site constraints

This directory is a constraints packet for a future documentation site. It is not a Fumadocs or Next.js application yet, and it must stay implementation-free until the docs-site task is explicitly unblocked in `TASKGRAPH.yaml`.

## Hard constraints

- Do not add `package.json`, Next.js config, Fumadocs config, MDX runtime wiring, generated route trees, lockfiles, or node package installs from this directory.
- Keep the docs unversioned unless a later task explicitly authorizes a small governance document.
- Treat CLI behavior, provider safety, and local-first storage rules as source-of-truth content that must be mirrored from the Python CLI and planning docs, not invented in the web layer.
- Do not add telemetry, analytics, cookie banners, or browser-cookie extraction flows.
- Provider write documentation must keep writes disabled until outbox, conflict review, dry-run, and fixture tests are complete.

## Constraint files

- `fumadocs-feature-inventory.md` records which Fumadocs capabilities are allowed, deferred, or forbidden before implementation.
- `fumadocs-implementation-checklist.md` defines the gate sequence for starting an app later without installing packages now.
- `routes-and-layouts.md` defines the future route map and layout boundaries.
- `mdx-components-and-patterns.md` defines safe MDX authoring patterns and component constraints.
- `export-and-distribution.md` defines export and distribution constraints for static documentation artifacts.

## Current CLI command documentation baseline

The root `README.md` is the user-facing command baseline for the current wave. Until later waves implement more commands, docs may describe only the available `ct version`, `ct doctor`, and `ct init` commands as runnable behavior. Future docs may list planned commands only when they are clearly labeled as planned, blocked, or not yet implemented.
