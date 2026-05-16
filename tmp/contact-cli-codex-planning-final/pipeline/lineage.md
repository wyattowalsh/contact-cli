# Lineage

## Lineage chain

```text
provider response
  -> source_record.id
  -> normalized_projection.source_record_id
  -> field_provenance.source_record_id
  -> canonical entity
  -> search_document
  -> outbound_mutation
```

## Why lineage matters

- Explain why a field exists.
- Rebuild canonical data after normalizer changes.
- Undo merges.
- Resolve conflicts.
- Debug provider-specific mapping bugs.
- Produce redacted audit exports.
