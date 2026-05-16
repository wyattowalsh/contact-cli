# Research Notes

## Verified facts used in this planning pack

- Codex reads and layers `AGENTS.md` files; nested files can provide closer-scope instructions.
- OAuth native-app best practice uses an external user agent, usually the browser, and PKCE for public native clients.
- Google People API supports contact sync tokens, token expiry behavior, deleted records during incremental sync, and ETag-based update conflict detection.
- Microsoft Graph contacts support contact folders and delta queries, with `@odata.nextLink` and `@odata.deltaLink` state URLs.
- CardDAV provides vCard-over-WebDAV address book access; WebDAV sync tokens support collection synchronization where available.
- JSContact is a standard JSON representation of contact card data, and RFC 9555 defines conversion with vCard.
- Windows ContactStore exposes contacts, contact lists, and change tracking, but modern third-party integration can require package identity.
- Apple supports app-specific passwords for third-party apps that access iCloud Mail, Contacts, and Calendar.
