# Generic CardDAV Connector

## Position

Use CardDAV for iCloud, Fastmail, Nextcloud, Radicale, Baikal, and other standards-based address books.

## Discovery flow

```text
1. Try /.well-known/carddav
2. Resolve current-user-principal
3. Resolve addressbook-home-set
4. List address book collections
5. Read supported-address-data and displayname
```

## Initial sync

```text
addressbook-query or PROPFIND href/getetag
  -> addressbook-multiget for changed resources
  -> store href, UID, ETag, vCard body
```

## Incremental sync

Preferred:

```text
DAV:sync-collection with stored sync-token
```

Fallback:

```text
PROPFIND collection for href/getetag
compare against stored href/etag map
fetch changed vCards
mark missing hrefs as tombstoned only after full enumeration succeeds
```

## Writes

```http
PUT new-uuid.vcf If-None-Match: *
PUT existing.vcf If-Match: <last-etag>
DELETE existing.vcf If-Match: <last-etag>
```

## Parser requirements

- Preserve unknown x-properties.
- Preserve UID and REV when useful.
- Handle folded lines and escaping.
- Support vCard 3.0 and 4.0.
- Round-trip provider-specific fields where possible.

## Risks

- Servers vary in discovery quality.
- Some servers do not support WebDAV sync tokens.
- Some servers rewrite vCards after PUT.
- Authentication method varies by provider.
