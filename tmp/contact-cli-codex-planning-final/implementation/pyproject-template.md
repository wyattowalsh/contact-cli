# pyproject.toml Template

This is a planning template, not final code.

```toml
[project]
name = "contact-cli"
version = "0.1.0"
description = "Local-first contacts and relationship graph CLI"
readme = "README.md"
requires-python = ">=3.13"
dependencies = [
  "typer>=0.16",
  "rich>=14",
  "pydantic>=2",
  "pydantic-settings>=2",
  "sqlmodel>=0.0.24",
  "alembic>=1.16",
  "platformdirs>=4",
  "keyring>=25",
  "httpx>=0.28",
  "tenacity>=9",
  "loguru>=0.7",
  "phonenumbers>=9",
  "email-validator>=2",
  "rapidfuzz>=3",
]

[project.scripts]
ct = "contact_cli.app:app"

[project.optional-dependencies]
google = []
microsoft = ["msal>=1"]
carddav = ["lxml>=5"]
tui = ["textual>=5"]
dedupe = ["dedupe>=3"]
splink = ["splink>=4", "duckdb>=1"]
encryption = []
dev = ["pytest", "pytest-cov", "ruff", "ty"]

[tool.ruff]
target-version = "py313"
line-length = 100

[tool.pytest.ini_options]
testpaths = ["tests"]
addopts = "--strict-markers"
markers = [
  "integration: provider fake or live integration tests",
  "slow: slow tests",
  "native: OS-native helper tests",
]
```

Validate dependency versions before finalizing. Do not assume every optional dependency supports Python 3.13 without CI proof.
