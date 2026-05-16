# Data Contracts

## Raw source record contract

```json
{
  "provider": "google",
  "source_account_id": "src_123",
  "address_book_id": "book_123",
  "remote_id": "people/c123",
  "remote_version": "etag-or-change-key",
  "raw_payload_json": "{...}",
  "raw_hash": "sha256:...",
  "deleted": false,
  "observed_at": "2026-05-15T00:00:00Z"
}
```

## Normalized projection contract

```json
{
  "source_record_id": "sr_123",
  "normalizer_version": "google_people:v1",
  "names": [],
  "contact_points": [],
  "identity_claims": [],
  "organizations": [],
  "notes": [],
  "unsupported": {}
}
```

## Match candidate contract

```json
{
  "candidate_id": "cand_123",
  "left_person_id": "person_a",
  "right_person_id": "person_b",
  "score": 0.92,
  "decision": "needs_review",
  "features": {
    "same_email": true,
    "name_similarity": 0.88,
    "same_org": true
  }
}
```

## Outbound mutation contract

```json
{
  "mutation_id": "mut_123",
  "source_account_id": "src_123",
  "remote_id": "people/c123",
  "operation": "update",
  "base_remote_version": "etag",
  "patch_json": "{...}",
  "risk": "medium"
}
```
