# Routes and layouts constraints

This file defines a future route and layout contract only. Do not create app routes, layouts, Next.js files, or generated route trees during the constraints phase.

## Route map

- `/` — Overview, safety model, current wave status, and links to command docs.
- `/getting-started` — Installation, `ct init`, `ct doctor`, and local filesystem behavior.
- `/commands` — Implemented command index generated or checked against CLI help.
- `/commands/version` — `ct version` and `ct --version` behavior.
- `/commands/doctor` — `ct doctor`, JSON output, and safe readiness checks.
- `/commands/init` — `ct init`, base directory behavior, and absence of credentials/provider sync.
- `/concepts/local-first` — Raw snapshots, normalization, canonical graph, provenance, and reversible operations.
- `/concepts/safety` — Browser-cookie ban, provider-write blocks, dry-run requirements, and explicit consent.
- `/providers` — Provider capability overview with read-only and write-blocked status clearly labeled.
- `/sync` — Future sync planning, outbox, conflict review, and dry-run concepts.
- `/dedupe` — Future audited dedupe and human review workflow.
- `/reference/config` — Future local configuration reference without secrets or credentials.

## Layout constraints

- Global navigation must separate implemented commands from planned or blocked workflows.
- Every provider page must display write capability status before any setup instructions.
- Destructive or remote-write docs must include dry-run and confirmation requirements.
- The footer must not include telemetry scripts or external tracking pixels.
- Layouts must work for static export and local preview without provider credentials.

## Additional local command routes

- `/commands/contact-add` documents `ct contact-add` as a local-only contact creation command.
- `/commands/contacts` documents `ct contacts` as a local-only listing command.
- `/commands/search` documents `ct search` as local-only search over the Contact CLI store.

- `/commands/contact-show` documents `ct contact-show` as a local-only detail command.
- `/commands/contact-update` documents `ct contact-update` as a local-only edit command.
- `/commands/contact-delete` documents dry-run-by-default `ct contact-delete`.

- `/commands/import-csv` documents raw-first `ct import-csv`.
- `/commands/import-vcard` documents raw-first `ct import-vcard`.
- `/commands/export-csv` documents local-only `ct export-csv`.
- `/commands/export-vcard` documents local-only `ct export-vcard`.

- `/commands/import-jscontact` documents raw-first `ct import-jscontact`.
- `/commands/export-jscontact` documents local-only `ct export-jscontact`.
- `/commands/dedupe-candidates` documents non-destructive `ct dedupe-candidates`.
- `/commands/dedupe-merge-preview` documents non-destructive `ct dedupe-merge-preview`.
- `/commands/dedupe-review` documents audited `ct dedupe-review` decisions without auto-merge.
- `/commands/provider-fixture-pull` documents sanitized fixture-only `ct provider-fixture-pull`.
- `/commands/sync-plan-fixture` documents dry-run-only `ct sync-plan-fixture`.
- `/commands/audit-assure` documents deterministic local `ct audit-assure` release checks.
