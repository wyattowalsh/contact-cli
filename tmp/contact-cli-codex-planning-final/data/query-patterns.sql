-- Hot query patterns for index review.
SELECT * FROM source_records WHERE source_account_id = ? AND address_book_id = ? AND remote_id = ?;
SELECT * FROM contact_points WHERE kind = ? AND normalized_value = ? AND deleted_at IS NULL;
SELECT * FROM identity_claims WHERE kind = ? AND provider = ? AND normalized_value = ?;
SELECT * FROM sync_states WHERE source_account_id = ? AND address_book_id = ? AND cursor_type = ?;
SELECT * FROM dedupe_candidates WHERE status = ? ORDER BY score DESC LIMIT 100;
SELECT * FROM conflicts WHERE status = 'open' ORDER BY created_at LIMIT 100;
SELECT * FROM audit_events WHERE entity_type = ? AND entity_id = ? ORDER BY created_at DESC LIMIT 100;
SELECT person_id FROM search_documents_fts WHERE search_documents_fts MATCH ? LIMIT 50;
