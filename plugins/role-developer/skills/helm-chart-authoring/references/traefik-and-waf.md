# Traefik wrapper charts and WAF

Existing chart: `charts/itlusions-traefik` in ITL.Helm.Charts. Extend it rather than writing another.

## Traefik
- Gateway API CRDs are not installed by the chart. Check the version the Traefik release's provider docs list and compare it with the cluster's `bundle-version` annotation; upgrading CRDs is cluster-wide, so plan it separately.
- Helm installs `crds/` once and never upgrades them.
- `GatewayClass` is cluster-wide: give each instance its own name.
- A `providers.kubernetesGateway.namespaces` filter hides `HTTPRoute`s in other namespaces, even with listeners set to `from: All`.
- The Traefik ClusterRole reads Secrets cluster-wide (TLS), so Trivy KSV-0041 needs a documented exception.

## WAF: ModSecurity CRS plus Traefik plugin
Use `github.com/madebymode/traefik-modsecurity-plugin` (maintained fork; check for a newer tag) with the `owasp/modsecurity-crs` nginx image, `strictWAF: true`.

- Point the CRS `BACKEND` at a dummy that answers 200 to everything, never at the real application: the plugin follows the app's redirects and breaks login flows.
- The dummy can be a second container of the same CRS image running a small `return 200` nginx config, which adds no extra image to patch.
- Set `ALLOWED_METHODS`; the CRS default rejects `PUT`, `PATCH` and `DELETE`, which breaks REST APIs.
- Attach the middleware per route, not on the entry point: default rules reject Git over HTTP and LFS, registry uploads, Matrix media, gRPC and WebDAV.
- On `Ingress`: annotation `traefik.ingress.kubernetes.io/router.middlewares: <ns>-<name>@kubernetescrd`. `HTTPRoute`/`IngressRoute` need the middleware in their namespace unless cross-namespace references are allowed.
- Ship the example in `DetectionOnly`. Traefik needs egress to `plugins.traefik.io` at startup.
- It fails closed (502), so run two or more replicas in production.
- A WAF on routes does not cover other LoadBalancer ports (dashboard/API 8080, metrics 9100); report those separately.

## Isolation, logging and tuning
- Instances sharing a cluster need their own `ingressClass.name`, `providers.kubernetesIngress.ingressClass`, `providers.kubernetesCRD.ingressClass` and `gatewayClass.name`, plus `ingressClass.isDefaultClass: false`. The CRD class filter applies to routes, not to `Middleware`.
- `HTTPRoute` `ExtensionRef` is namespace-local; offer a list of namespaces that each get a `Middleware`.
- Secrets leak from three places in the CRS image: audit log parts (set `AZ`; any `H` logs matched values), nginx access log (`ACCESSLOG=/dev/null`) and nginx error log (`LOGLEVEL=crit`). `AZ` still logs the query string.
- Raising `MODSEC_REQ_BODY_NOFILES_LIMIT` to 10 MiB needs a plugin `timeoutMillis` above the inspection time (about 0.4 s per MB), else 502.
- Rule exclusions: mount files as `rules/REQUEST-900-EXCLUSION-RULES-BEFORE-CRS.conf` and `rules/RESPONSE-999-EXCLUSION-RULES-AFTER-CRS.conf` (subPath, with a checksum annotation).
- Git over HTTP is blocked by 920420 (content type) and 930130 (`.git` path).
- Add a chart `.ciconfig` with `values-files` so CI renders the off-by-default templates; the security scan still renders defaults only, so an exception for a finding in those templates would be flagged stale.

## Test matrix before calling it working
Normal GET/POST 200; SQLi, XSS and path traversal 403; `PUT`/`PATCH`/`DELETE`; app content types (git, OCI, media, gRPC); WebSocket upgrade; app 302 reaches the client; body over the limit 413; WAF scaled to 0 gives 502. Cover `HTTPRoute`, `Ingress` and `IngressRoute`.

Send the oversized-body case last or restart `kubectl port-forward` after it; the reset connection can kill the forward and fail the next request.
