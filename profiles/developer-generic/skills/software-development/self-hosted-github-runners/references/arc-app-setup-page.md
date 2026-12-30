# ARC GitHub App setup page: session notes

Source: building the itlusions-actions-runner chart (feature/itlusions-actions-runner, ITL.Helm.Charts). Lessons from user corrections and from testing.

## What the chart ships
- `setup/manifest.json`: GitHub App manifest. Org permission `organization_self_hosted_runners: write`, private app (`public: false`), webhook off. Keep it the only source of truth.
- `setup/setup.html`: a page with a button that POSTs the manifest to `https://github.com/organizations/<org>/settings/apps/new`, plus manual steps for creating the App by hand. Both paths must give the same App.
- Templates (off by default, `setupPage.enabled`): ConfigMap with the page, oauth2-proxy Deployment (v7.13.0, digest-pinned), Service, Traefik IngressRoute, KeycloakOIDCClient, and secrets generated with `lookup` so upgrades keep them.

## Rules the user set
- All docs, comments, and the setup page text are in English.
- Nothing hardcoded: no org, hostname, namespace, or realm in defaults. Required values are enforced in the schema.
- The setup page must be behind Keycloak login. Access is limited to a realm role (`itl-runner-admin`). The role must be created in the Tenants repo, not in this chart.

## oauth2-proxy flags that worked (v7.13.0)
- `--provider=keycloak-oidc`, `--oidc-issuer-url`, `--client-id`, `--redirect-url`
- `--allowed-role=<realm-role>` (repeatable)
- `--upstream=file:///srv/setup` serves a static directory
- `--skip-provider-button=true`, `--cookie-secure=true`, `--reverse-proxy=true`
- Env vars: `OAUTH2_PROXY_CLIENT_SECRET`, `OAUTH2_PROXY_COOKIE_SECRET`
- Runs as UID 65532. Use `readOnlyRootFilesystem: true`; no writes are needed.
- Readiness: `/ping`.

## Pitfalls
- A schema `if/then` that requires fields when `enabled: true` must not break the default. An `issuerUrl` pattern like `^https://` rejects the empty default. Use `^(https://.+)?$`.
- `write_file` refuses to save Go-template YAML because it fails YAML validation. Generate the template files with a Python script, then delete the script.
- Keep the page's manifest in sync with `manifest.json`. The page holds its own copy in the JS. A check that compares them catches drift.

## Not verified
- The Keycloak login end to end, and the realm role in the real Tenants repo.
- The GitHub App creation flow through the real UI. The manual steps are written from GitHub's UI as I knew it and may have drifted.
- Real registration. With a dummy key the scale set stays Pending with a 401, which is the expected result.
