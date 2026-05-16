# Honest Review Audit

## Strengths

- The plan is local-first and avoids provider lock-in.
- Raw record preservation enables replay and recovery.
- Provider adapters behind a contract are the right seam.
- The CLI is scriptable and has safe dry-run defaults.

## Findings

### P1/S1: Browser cookie default would be unsafe

Confidence: 0.97

The original request to use browser cookies by default would create credential-exfiltration risk and provider brittleness. The refined plan uses browser-assisted OAuth, where the browser keeps cookies and the CLI receives only OAuth results.

### P1/S1: Incorrect dedupe merge can cause lasting damage

Confidence: 0.92

Contacts are personal and ambiguous. Auto-merge must be limited to deterministic high-confidence cases, with human review and undo for the rest.

### P1/S2: Provider writes without concurrency markers can overwrite remote changes

Confidence: 0.90

Google etags, Microsoft delta/version semantics, and CardDAV ETags must be respected.

### P2/S2: vCard conversion can be lossy

Confidence: 0.86

The plan must preserve raw payloads and unknown x-properties because provider-specific vCard extensions are common.

### P2/S2: Optional dependencies can derail packaging

Confidence: 0.80

Dedupe, Splink, SQLCipher, native helpers, and libpostal-style features should be optional extras.

## Approval gate

Do not implement remote writes or native write helpers until M0-M7 are stable and tests cover conflicts, retries, and redaction.
