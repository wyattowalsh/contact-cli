# Progressive Disclosure Model

## Reader paths

### 10-minute path

- `START_HERE.md`
- `AGENTS.md`
- `reviews/skill-audit.md`

### 1-hour product/architecture path

- `docs/01-product-brief.md`
- `architecture/00-system-overview.md`
- `data/00-data-model-overview.md`
- `pipeline/00-sync-pipeline.md`
- `security-privacy/00-security-posture.md`

### Implementer path

- `implementation/package-layout.md`
- `implementation/python-conventions.md`
- relevant nested `AGENTS.md`
- relevant task in `codex/tasks/`

### Reviewer path

- `reviews/honest-review-findings.md`
- `codex/review-checklist.md`
- relevant ADRs

## File design rule

Each document should answer one question. Put cross-cutting decisions in ADRs. Put runnable work in `codex/tasks/`. Put stable implementation rules in nested `AGENTS.md` files.
