# Extension System

## V1 position

No arbitrary plugin execution in V1. Provider adapters are first-party modules.

## V2 extension direction

Add extension points only after the core contracts stabilize:

- Import/export format plugins.
- Provider adapters.
- Search backends.
- Dedupe scoring backends.
- Report generators.

## Extension safety

Plugins must not receive OAuth tokens unless explicitly granted. They should operate through typed service interfaces, not raw DB handles.

## Possible plugin contract

```python
class ImporterPlugin(Protocol):
    name: str
    version: str
    async def detect(self, path: Path) -> bool: ...
    async def import_records(self, path: Path) -> list[RawImportRecord]: ...
```

## Why defer plugins

- Contact data is sensitive.
- Provider sync semantics are already complex.
- Plugins increase supply-chain and permission risk.
- The core repository and service contracts need real usage before extension stability.
