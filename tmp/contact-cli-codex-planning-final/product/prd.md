# Product Requirements Document

## Problem

Users accumulate contacts across Google, iCloud, Outlook, Microsoft 365, CardDAV servers, macOS Contacts, Windows Contacts, CSV files, vCards, and CRM exports. Existing tools usually optimize for one provider or one UI. They rarely provide local-first control, reversible dedupe, provider provenance, or scriptable workflows.

## Product goal

Create a CLI that lets users treat their contacts as a durable, queryable, auditable personal graph while preserving interoperability with standard contact formats and providers.

## MVP definition

The MVP is valuable when a user can:

1. Initialize a local contacts database.
2. Import vCard and CSV files.
3. Add and edit local contacts.
4. Search contacts quickly.
5. See source provenance for a field.
6. Run deterministic dedupe scan and review proposed merges.
7. Configure one cloud provider in read-only sync mode.
8. Export contacts back to vCard.

## V1 definition

V1 adds:

1. Google read/write sync.
2. Microsoft read/write sync.
3. Generic CardDAV read/write sync.
4. Conflict review.
5. Merge undo.
6. Browser-assisted OAuth.
7. OS keychain secrets.
8. Audit logs and redacted support bundles.

## V2 definition

V2 adds:

1. macOS native helper.
2. Windows native helper.
3. Textual TUI.
4. Optional advanced entity-resolution backends.
5. Optional semantic search.
6. Relationship graph analytics.
7. Follow-up workflows.

## Success metrics

- A full local import of 10,000 contacts finishes without data loss.
- Dedupe produces reviewable candidates without silently merging ambiguous people.
- A provider sync interruption can resume without duplicate creates.
- Every provider write can be traced to a local operation and user decision.
- Users can export a standard vCard backup at any time.
