# Canonical Data Model

The canonical model is a graph.

```text
Person
  has many Names
  has many ContactPoints
  has many IdentityClaims
  has many OrganizationMemberships
  has many Notes
  has many Interactions
  has many Tags
  has many RelationshipEdges
```

## Design constraints

- People are not provider records.
- Contact points can belong to multiple source records but should be represented once canonically when normalized values match.
- Provider-specific fields stay in source records unless promoted by a normalization rule.
- Field provenance links canonical values back to source records.

## Core entities

| Entity | Purpose |
|---|---|
| `canonical_people` | Stable local person node. |
| `person_names` | Structured names and display names. |
| `contact_points` | Email, phone, address, URL, social profile. |
| `identity_claims` | Provider profile IDs, usernames, external IDs. |
| `organizations` | Company, institution, household, group. |
| `organization_memberships` | Role/title/department over time. |
| `relationship_edges` | Person-to-person or person-to-org relationships. |
| `notes` | User notes and imported notes. |
| `interactions` | Meetings, calls, emails, or manually logged events. |
| `field_provenance` | Source evidence for canonical fields. |
