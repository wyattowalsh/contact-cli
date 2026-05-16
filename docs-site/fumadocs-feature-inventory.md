# Fumadocs feature inventory constraints

This inventory exists to constrain a future Fumadocs implementation. It is not permission to install Fumadocs, Next.js, React, MDX packages, or generated app files.

## Allowed later, after the docs-site task is unblocked

- Static documentation pages sourced from repository Markdown or MDX.
- Navigation generated from a hand-reviewed route map.
- Search over public documentation content only.
- Code blocks for documented `ct` commands and configuration examples.
- Admonitions for safety-critical warnings, destructive-operation dry runs, provider-write blocks, and local-first behavior.

## Deferred until explicit approval

- Versioned docs, because repository policy keeps docs unversioned by default.
- Generated API reference pages, because the CLI and provider contracts are still evolving.
- Hosted search services, because external indexing can create telemetry or privacy obligations.
- Authentication-gated docs, because public local-first documentation should not require accounts.
- Interactive provider demos, because provider writes and live provider access are blocked until later waves.

## Forbidden in the constraints phase

- Creating a runnable Next.js application.
- Adding package manifests, lockfiles, Fumadocs configuration, or build scripts.
- Reading, decrypting, exporting, replaying, scraping, or storing browser cookies.
- Documenting provider writes as available before outbox, conflict review, dry-run, and fixture tests are complete.
- Adding analytics or telemetry by default.
