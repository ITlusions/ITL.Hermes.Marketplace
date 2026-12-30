# Envoy Gateway upgrades

## Before changing versions

- Read the release notes of every minor in between, and compare the running and target versions with the compatibility matrix.
- Read the Gateway API CRD `bundle-version` annotation on the live cluster; do not infer it from the Cilium version, because DOKS can ship an older one than Cilium documents.
- `infra` runs its own Envoy Gateway and not the managed `cilium` GatewayClass, which lacks the auth, Lua, patch and tracing features in use.
- DOKS owns the Gateway API CRDs: upgrade only the Envoy Gateway CRDs, and check that the new CRD chart does not install an admission policy that blocks the provider's updates (`crds.enabled: false` for the Gateway API part).
- From 1.8, `%` in a direct response body is a command operator, so binary bodies such as `favicon.ico` must not contain it. Check live ConfigMaps, tenant ones included.
- When `compression` becomes `compressor`, give each entry `brotli: {}` or `gzip: {}`; a bare rename turns compression off silently.
- The new version does not arrive by merge: `make cluster` passes the chart version to Argo CD.

## Test on kind

1. Three phases with the same request matrix: base branch on the old version, new resources on the old version (state after merge), then the upgrade. Add a fourth for the rollback.
2. Install the CRDs and controller from the values of the rendered Argo CD Applications, and apply the gateway resources rendered from the repo charts, with mock backends and a mock Keycloak. Install the provider's Gateway API CRDs first, copied from the live cluster with a read-only `kubectl get crd -o json` (strip metadata and status). Create the OIDC client Secrets the SecurityPolicies reference, or their routes answer 401.
3. Include negative cases (wrong basic-auth password, bad JWT) and confirm every policy, the Wasm one included, appears in the status output. A policy that is never applied lets every positive check pass.
4. Also check controller errors beyond missing mock services, that no admission policy was added, and that the CRD bundle version is unchanged.
5. `egctl x translate` is a pre-check only: it cannot load Wasm policies and needs `targetRefs` instead of `targetSelectors`.
