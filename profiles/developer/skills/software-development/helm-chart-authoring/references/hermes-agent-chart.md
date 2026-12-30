# Hermes Agent on Kubernetes

Chart: `charts/itlusions-hermes` in ITL.Helm.Charts. Verify these against the target image; upstream changes them between releases.

## Image behaviour
- Versions are `vX.Y.Z` tags on `nousresearch/hermes-agent`; older date-style tags are stale.
- Starts as root and drops to uid 10000 through s6-overlay. State lives in `/opt/data`.
- The gateway serves the Webapp (port 9120) only when `webapp.*` is set in `config.yaml`; there is no env switch, so an init container writes it.
- `hermes dashboard` (port 9119) is deprecated upstream but still runs.
- Non-loopback web UIs refuse to serve without a sign-in provider: `HERMES_DASHBOARD_OIDC_*` or `HERMES_DASHBOARD_BASIC_AUTH_USERNAME/_PASSWORD/_SECRET`.

## Split gateway and dashboard
- Two Deployments on one ReadWriteOnce volume, with required pod affinity to the same node.
- Dashboard: `command: [/opt/hermes/.venv/bin/hermes, dashboard, ...]`, bypassing s6 so no second gateway starts. Set `HERMES_HOME` and `HOME` to `/opt/data`; wait for `gateway_state.json` in an init container.
- The dashboard reports the gateway as stopped because it cannot see the other pod's process. Confirm health inside the gateway pod.
- Tell the user the limit: the split does not isolate data, since both pods hold the same keys and memory, and the UI controls an agent with a terminal. Recommend keeping the UI off the public internet; split anyway if they ask.

## Claude without an API key (Workload Identity Federation)
- SPIRE is the issuer for pod identities; JWT audience is `https://api.anthropic.com`; the rule subject is the exact SPIFFE ID.
- Do not hand Hermes a federated token directly (`key_cmd`): it has the `sk-ant-oat` shape, so Hermes presents itself as Claude Code. Use the chart's loopback proxy sidecar as a third-party `anthropic_messages` provider.
- Hermes omits `anthropic-version` on model discovery; a proxy must default it.
- Never name a helper script after a stdlib module (`token.py` breaks imports).
- Test without credentials: run the image with `--add-host api.anthropic.com:127.0.0.1`, a self-signed cert in `SSL_CERT_FILE` and a fake server, then inspect headers and system prompt. `-z` as root needs `HERMES_ALLOW_ROOT_GATEWAY=1`.
- In a cluster run `hermes` through `/command/s6-setuidgid hermes` with `HOME` and `HERMES_HOME=/opt/data` (bare `s6-setuidgid` is not on the `kubectl exec` path). The check: `kubectl exec deploy/<fullname> -c hermes -- /command/s6-setuidgid hermes sh -c 'HOME=/opt/data HERMES_HOME=/opt/data timeout 45 hermes -z "Reply with OK"'`.
- A Ready pod does not prove the login. On a 401 from the token exchange (proxy log), ask for the event in Claude Console > Workload identity and read `status.reason`: `match_subject_prefix` means the rule's subject differs from the token's `sub`, so fix the rule. A rule change needs no redeploy; rerun the check after the user saves it.
- Only the gateway pod has the identity and proxy. The dashboard shares `config.yaml`, so expect dashboard chat to fail with federation on; say so when offering federation together with a dashboard.
- Gateway pods need `fsGroup: 10000`: kind volumes are world-writable and hide the `Permission denied` that Longhorn gives.
- Trivy KSV-0109 flags `token = ...` lines in scripts shipped in a ConfigMap; use another variable name.

## Auditing agent actions
The agent has a terminal in its pod, so records kept there can be altered. Take evidence from outside: Keycloak user events, runtime process/network tracing (Tetragon), and the audit logs of target systems reached with accounts dedicated to the agent. A plugin on the `pre_tool_call`/`post_tool_call` and approval hooks adds context only. Check what actually runs on the cluster before presenting any of these as in place.

## Workload identity (SPIFFE)
- Optional and off by default: a `ClusterSPIFFEID` for the gateway pod only, the `csi.spiffe.io` volume and a `spiffe-helper` native sidecar writing a JWT-SVID to a memory volume; follow `examples/spire-jwt-verify-demo` in ITL.Identity.Spire. Give the dashboard its own ServiceAccount.
- Consumers match the full SPIFFE ID, because a cluster-wide fallback registration gives most pods an ID in the trust domain.
- Keycloak's JWT authorization grant needs a confidential client, so it is not secretless.
- Test on kind with the `spire-crds` and `spire` charts; decode only `sub`, `aud`, `iss`, never print the token.

## Claude API without a stored key (Anthropic Workload Identity Federation)
- Anthropic has no app-manifest flow for keys and its Admin API cannot create them. For keyless access use WIF (`platform.claude.com/docs/en/manage-claude/workload-identity-federation`): check it before proposing a setup page or a pasted key.
- Issuer choice: SPIRE (`https://trust.itlusions.com`, public discovery) needs no client secret; Keycloak's issuer is the realm URL `https://sts.itlusions.com/realms/<realm>`, not the bare host. SVID audience is `https://api.anthropic.com`, lifetime at most the issuer's maximum (1h default).
- Registering an issuer grants nothing; the federation rule does. Match one exact `sub` (SPIFFE ID or a dedicated service account), never any token from a realm or trust domain, because every match spends the organization's API budget.
- Registration happens in the Console under Keys > Workload identity; the user signs in.
- The SDK reads federation env vars only when no credential argument is passed, and Hermes passes one, so env vars alone do nothing. Check the pinned image before promising support.
- From reading the code, a federated `sk-ant-oat*` token on the native host would be classed as a subscription login and get Claude Code identity headers. Inspect the outgoing headers before shipping any token helper.

### Proving a federation rule
Before touching chart or app, run a temporary pod in the live cluster (within the user's test request): the namespace and ServiceAccount named in the rule's `sub`, a `spiffe-helper` sidecar with the Anthropic audience, and the image running the SDK with explicit `WorkloadIdentityCredentials` (rule, organization, service account and workspace IDs). Print only `iss`, `sub`, `aud` and the reply, then delete the namespace after checking it did not exist before. This proves the login only, not that the application can use it.

## Seeing what the image sends to the model API
Run the image with `--entrypoint sh`, `--add-host api.anthropic.com:127.0.0.1`, a self-signed certificate in `SSL_CERT_FILE` and a mock HTTPS server that logs headers and bodies, then call `hermes -z "<prompt>"` (one-shot). As root, set `HERMES_ALLOW_ROOT_GATEWAY=1` or the gateway refuses to start. A reply alone proves nothing: read the logged auth headers, since an ignored credential setting still sends a placeholder key. A `key_cmd` belongs under `providers.<name>` in `config.yaml` (the `custom_providers` list form ignored it on the tested image). Do not give a mounted helper script a standard-library module name (`token.py`): it shadows the module and fails with a circular-import error.

## AI workload gaps to report
Unrestricted egress is the largest; also no spending limit, approvals not pinned by the chart, and no runtime tracing policy for the namespace.

## kind checks
Both pods Ready; no `gateway run` process in the dashboard pod; allowed peer reaches 9119, other peers and the gateway pod's ports time out; anonymous `/api/sessions` 401; `POST /auth/password-login` wrong 401, right 200.
