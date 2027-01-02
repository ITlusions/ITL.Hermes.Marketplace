# Internal-only, login-protected endpoint in a Helm chart (Flask + OIDC)

Pattern used for the runner setup page (ITL.Helm.Charts, charts/itlusions-actions-runner). It replaces an external auth proxy such as oauth2-proxy. The user prefers in-app OIDC.

## Shape
- Flask app in `setup/app/app.py`, served by gunicorn with `app:create_app()`.
- Routes under a prefix, here `/setup`: `healthz` (public), `login`, `callback`, `logout`, and `/` (role-gated).
- Login uses Authlib `OAuth` with `server_metadata_url = <issuer>/.well-known/openid-configuration`, scope `openid profile email`.
- Role gate: the token's `realm_access.roles` must contain `ALLOWED_ROLE`. Anonymous users get a 302 to login. Users without the role get 403.
- Settings come from env vars, and `create_app()` refuses to start if a required one is empty.
- Session cookie: secure, HTTP-only, SameSite=Lax, `SECRET_KEY` from env.

## Chart wiring
- Secrets generated once with `lookup` (keep on upgrade): the OIDC client secret, in both the Keycloak namespace and the release namespace, and a session key.
- Env vars come from `secretKeyRef`, never inlined.
- KeycloakOIDCClient redirect: `https://<host>/<prefix>/callback`.
- Traefik IngressRoute: `Host(...) && PathPrefix(...)`, TLS secret, and a `Middleware` with `ipAllowList` for internal ranges. The allowlist must not be empty.
- Readiness probe on the health route.
- Schema: `image`, `hostname`, `allowedSourceRanges` and the rest are required only inside the `if enabled / then required` block. Otherwise the default off-path fails (see SKILL.md pitfalls).

## Dockerfile
- Build from the directory that holds the app and the static page. The context is `setup/`, so copy `app/requirements.txt` and `app/app.py` explicitly.
- Fixed non-root uid (65532). Run with `readOnlyRootFilesystem: true`. The app needs no writes.
- Start with gunicorn in exec form: bind to all interfaces on port 8080, `--workers 2`, app `app:create_app()`.
- Verify: `docker build`, then `docker run -e ...`, then `curl /<prefix>/healthz` (200) and `curl -w %{http_code} /<prefix>/` (302). `curl -w %{redirect_url}` prints empty in some shells. Use the status code.

## Tests (pytest, no network)
- Fake the issuer: monkeypatch `client.load_server_metadata` to return the discovery dict, so `login` builds its redirect without DNS.
- Fake the token exchange: monkeypatch `client.authorize_access_token` to return `{"userinfo": {...}}`. Test a missing role (403) and a present role (302, then 200).
- Test the logout clears the session, and that a missing setting raises.
- Install `requests` too. Authlib's flask_client imports it, and the import fails without it.

## Pitfalls
- Keycloak puts `realm_access.roles` in the access token only, not in userinfo/ID token. Read roles from the access token, and fake that shape in tests.
- cert-manager ignores annotations on a Traefik IngressRoute. Render an explicit `Certificate`.
- gunicorn with `readOnlyRootFilesystem: true` crashes without a writable `/tmp`: mount an emptyDir (test with `docker run --read-only`).
- On Windows, helm/kubectl/python cannot open MSYS `/tmp/...` paths given as arguments reliably; use `C:/Users/.../Temp`. Use `curl -o NUL`, not `-o /dev/null`.
- `write_file` rejects Helm template YAML. Generate templates from a Python script in Temp, run it, then delete it.
- Heredocs in bash on this Windows host can be blocked or misquoted. Write the script file, then run it.
- The app is not verified against a real Keycloak until a real login is tried. Say so in the README.
