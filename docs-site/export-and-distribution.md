# Export and distribution constraints

Future docs-site output must be safe to build, preview, and distribute without provider credentials or remote side effects.

## Static export constraints

- Prefer static export for public documentation.
- Build output must not contain secrets, provider tokens, local user paths, or generated credential placeholders.
- Build and preview commands must not contact Google, Microsoft, CardDAV servers, or any contact provider.
- Search indexes must include public docs content only.
- Docs remain unversioned unless a future task explicitly approves versioning governance.

## Distribution constraints

- Published docs must clearly label the project as Contact CLI and the executable as `ct`.
- Published docs must preserve local-first safety language and provider-write disabled status.
- Offline or archived copies must retain safety callouts and planned/blocked command labels.
- Any future external hosting must be reviewed for telemetry defaults before enabling analytics.

## Release checklist for future implementation

- Confirm root CLI help and command docs match.
- Confirm README command examples match implemented commands.
- Confirm blocked provider writes are still described as blocked unless unblocked by completed tests.
- Confirm no package or export artifact requires browser cookies or provider credentials.
