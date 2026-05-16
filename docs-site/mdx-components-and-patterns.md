# MDX components and patterns constraints

This file constrains future MDX authoring. It does not introduce an MDX runtime or component library.

## Required patterns

- Use short, task-focused pages with one primary command or concept per page.
- Label command examples as implemented, planned, blocked, or future.
- Keep provider safety warnings close to provider setup and sync examples.
- Prefer deterministic examples that run locally without network access.
- Include provenance and raw-record notes when documenting normalization or canonical fields.

## Future component contracts

- `CommandExample` must show the exact `ct` command and whether it is safe to run.
- `SafetyCallout` must support Browser-cookie ban notices, provider-write disabled states, and dry-run requirements.
- `ProviderStatus` must separate read support, write support, required consent, and fixture-test status.
- `DataFlow` must show raw source records before normalized records and canonical person graph output.
- `PlannedFeature` must prevent planned commands from being presented as runnable.

## Forbidden patterns

- Hidden network calls in examples or components.
- Copy buttons that include destructive commands without `--dry-run` where applicable.
- Provider write examples without conflict-review and pull-first context.
- Cookie extraction instructions, browser profile scraping, or credential exfiltration examples.
- Generated changelog/version switchers unless docs versioning has been explicitly approved.
