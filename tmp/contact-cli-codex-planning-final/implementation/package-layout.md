# Package Layout

```text
contact-cli/
  pyproject.toml
  README.md
  AGENTS.md
  src/contact_cli/
    __init__.py
    app.py
    cli/
      __init__.py
      root.py
      contacts.py
      source.py
      sync.py
      dedupe.py
      search.py
      export.py
      audit.py
    config/
      __init__.py
      paths.py
      settings.py
    db/
      __init__.py
      engine.py
      models.py
      migrations/
      repositories/
        people.py
        source_records.py
        sync_state.py
        audit.py
    domain/
      __init__.py
      models.py
      enums.py
      identifiers.py
      normalization.py
      provenance.py
    providers/
      __init__.py
      base.py
      google_people.py
      microsoft_graph.py
      carddav.py
      imports.py
      macos_helper.py
      windows_helper.py
    sync/
      __init__.py
      engine.py
      plan.py
      outbox.py
      conflict.py
      retry.py
    dedupe/
      __init__.py
      blocking.py
      scoring.py
      review.py
      merge.py
    search/
      __init__.py
      fts.py
      ranking.py
      query_parser.py
    security/
      __init__.py
      auth.py
      keyring.py
      redaction.py
    audit/
      __init__.py
      events.py
      support_bundle.py
    tui/
      __init__.py
      app.py
  tests/
    conftest.py
    unit/
    integration/
    fixtures/
```

## Module rules

- `domain` has no DB or network imports.
- `providers` depends on `domain` and provider auth, not repositories directly except through service interfaces.
- `sync` orchestrates repositories and providers.
- `cli` calls services, not low-level providers.
- `db.models` should not contain provider-specific business logic.
