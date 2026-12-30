# GitHub App roundtrip from an in-cluster setup page (ARC)

Replaces the older manual flow (localhost redirect, copy code, kubectl create secret) and the oauth2-proxy variant. Login is in-app OIDC (Flask).

## Flow
1. Page posts the manifest to `https://github.com/organizations/<org>/settings/apps/new?state=<csrf>` with `redirect_url=<base>/app-created` and `setup_url=<base>/installed`.
2. `/app-created`: check state and code format, `POST /app-manifests/{code}/conversions`, check the owner is the org, store `pending_*` keys, redirect to `https://github.com/apps/<slug>/installations/new`.
3. `/installed` and the page itself: ignore `installation_id` from the URL; sign an App JWT and ask `GET /app/installations`. Then write all three `github_app_*` keys in one patch and drop `pending_*`.
4. Owner still clicks "Create" and "Install". That is all.

## Chart
- Chart creates the credential Secret with no data and `helm.sh/resource-policy: keep`; skips it (via `lookup`) if a Secret exists that this release does not own. Tested: upgrade and uninstall keep the page-written data.
- ServiceAccount with a Role limited by `resourceNames` to that Secret, verbs get and patch.
- Organization URLs only; enforce in the values schema.
- ARC 0.15.1 picks up a later-filled Secret by itself (listener within ~30 s), no annotation nudge needed.

## Libraries and image
- Sign with `joserfc` (`jwt.encode(header, claims, RSAKey.import_key(pem))`); `authlib.jose` is deprecated. Pin `cryptography` too.
- gunicorn 27 starts a control socket that fails on a read-only root filesystem: add `--no-control-socket`.

## Checks that work
- Tests: fake GitHub verifies the JWT signature, `iss` and lifetime; fake Secret store records patches.
- Run tests inside the target Python image with `-W default` to surface deprecations.
- Live, non-mutating: inside the pod, read the Secret, send an empty patch, and call the installation lookup with the patch method stubbed out.

## Not yet tested
A real App creation and installation through the page, and a browser login through Keycloak.
