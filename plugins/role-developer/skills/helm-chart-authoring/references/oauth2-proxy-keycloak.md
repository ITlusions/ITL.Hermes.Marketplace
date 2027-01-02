# oauth2-proxy in front of a static page, with Keycloak login

Verified on 2026-12-24 with `quay.io/oauth2-proxy/oauth2-proxy:v7.13.0`, digest
`sha256:56e3daedf765c7a1eea6e366fbe684be7d3084830ade14b6174570d3c7960954`.

## Flags confirmed with `docker run --rm <image> --help`
- `--provider=keycloak-oidc` (the Keycloak-specific provider; it supports `--allowed-role`)
- `--oidc-issuer-url=https://<sso-host>/realms/<realm>`
- `--client-id=<client>`, `--redirect-url=https://<host>/oauth2/callback`
- `--allowed-role=<realm-role>` (repeatable; restricts logins to members of the role)
- `--email-domain=*` (required so the email check does not reject users)
- `--upstream=file:///srv/<dir>` serves static files from a mounted directory, so no second web server is needed
- `--http-address` on all interfaces with port 4180, `--cookie-secure=true`, `--reverse-proxy=true`, `--skip-provider-button=true`
- Health endpoint: `/ping` (default)

## Environment variables (keep secrets out of args)
- `OAUTH2_PROXY_CLIENT_SECRET`: from a Secret key
- `OAUTH2_PROXY_COOKIE_SECRET`: from a Secret key, 16, 24 or 32 bytes

## Container facts
- Runs as UID 65532 (`docker inspect`), so set `runAsNonRoot: true`.
- The image has no `sh`: `docker run --entrypoint sh` fails. Debug with logs, not a shell.
- Works with `readOnlyRootFilesystem: true` when the static files come from a ConfigMap mount.

## How to confirm the flags parse
Start the container with a placeholder issuer. A startup error that names the issuer
discovery URL (`failed to discover OIDC configuration`) proves the flags and env vars were
accepted. A flag error prints the usage text instead.

## Not verified
- Login against a real Keycloak realm.
- That `file://` upstream serves `/` as expected in-cluster.
