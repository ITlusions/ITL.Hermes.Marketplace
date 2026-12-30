# spotinfo-logging (Alloy, Loki)

- The chart comes from `oci://registry.digitalocean.com/spotinfo`; confirm a version is published with `doctl registry repository list-tags spotinfo-logging` (`helm show` needs a registry login).
- A chart Job creates the bucket and a bucket-scoped Spaces key from a DigitalOcean token in `do-api-token`, stores it in `loki-object-storage` and removes the token. Key rotation needs the token again, so the provisioning recreates it when due.
- Loki is HA by default and needs three schedulable nodes.

## Verify

1. Loki and Alloy pods Running, `loki-object-storage` present, `do-api-token` gone.
2. Query through Grafana with the `grafana-admin` Secret over a port-forward: `/apps/dashboards/api/datasources/uid/loki/health`, then `/api/ds/query`. Keep the sub-path without a trailing slash, because a double slash returns the HTML page. Pass credentials via a curl config file, never on the command line.
3. The UI is `https://spotinfo-dev.cloud/apps/dashboards/explore`, reachable only on the machine running the dev proxy.

After the first install, `entry too far behind` errors are old pod logs being rejected, and memberlist join errors are replica startup.

## Dashboards

Datasource uid is `loki`; labels are `namespace`, `pod`, `container`, `app`. Some pods have no `app` label, so use `.*` as its "All" value. Check every panel query against Loki before handing over dashboard JSON. A UI import is not durable: put the JSON in the `spotinfo-logging` chart, which ships datasources and dashboards as `grafana_dashboard: "1"` ConfigMaps. When the user wants to see one now, POST it to `/api/dashboards/db` rather than asking them to paste it, and delete that copy before the provisioned one with the same uid arrives. Verify `meta.provisioned` and that each panel query returns series.

## Metrics and health dashboards

- The chart ships the PodMonitors (port `http-metrics`) and the NetworkPolicy access for Prometheus (`podMonitors.enabled`, `networkPolicy.prometheusClients`); keep only the metrics the dashboards use, because the repo limits series cardinality.
- Other namespaces that send spans (the API gateway) go in `networkPolicy.otlpNamespaces`, passed by `spotinfo-applications`.
- Confirm metric names on the live `/metrics` before writing panels.

## Retention

14 days, 90 on prod, chosen by the chart from the `environment` node label (`retention.perEnvironment`). A changed label takes effect only at the next install or sync. Loki deletes older logs, so warn that lowering it removes stored data. Check the running value on `/config` of a Loki pod, which shows it in weeks or hours.

Test chart changes on a disposable kind cluster with `examples/single.yaml`: label the nodes, install, relabel, upgrade, and read `/config`.

## Tracing (Tempo in the same chart)

- Tempo, the existing Alloy (OTLP 4317/4318) and the log bucket (prefix `traces/`); no second chart or collector. On by default in the chart; `examples/no-tracing.yaml` turns it off.
- A plain echo test app (`http-echo`) can only be a target for gateway spans, not for application instrumentation.
- Gateway spans are configured in `spotinfo-applications`, not in the logging chart: `spec.telemetry.tracing` on the `EnvoyProxy` (provider `OpenTelemetry`, `backendRefs` to Service `logging-alloy` port 4317, `samplingRate`) plus a `ReferenceGrant` in the logging namespace from `EnvoyProxy` in the gateway namespace to that Service. It works without an Envoy Gateway upgrade and arrives by push when the value is new in `values.yaml`.
- A further sender from a dynamically named namespace (tenant sidecars) needs a label selector in the chart's OTLP NetworkPolicy, because `networkPolicy.otlpNamespaces` takes names only.
- Per-environment sampling is done by the chart's Alloy from the `environment` node label (`tracing.sampling`), because Argo CD renders without cluster access. Keep `logging.gatewaySamplingPercent` at 100 (percentages multiply) and require a chart version that samples. Sending every span is untested under load; say so before `prod`.

## Request ID

- The gateway returns `x-request-id` on every response through `always_set_request_id_in_response` in the security-headers `EnvoyPatchPolicy`; it arrives by push. Check `Programmed`, a 200, a 401, the security headers and the ID in Loki.
- A client-supplied ID is kept, not replaced, so it is not unique or trustworthy; tell the user.

## End-to-end gateway trace test with hello world

1. Install `charts/spotinfo-hellowrld` in its own namespace with `route.enabled=true`, `route.gateway.namespace` set to the gateway's namespace (the chart default does not match this cluster) and a hostname under the dev domain.
2. Send requests from Windows with `curl -sk --resolve <host>:443:127.0.0.1`, enough for the sampling rate (about 1000 at 1%), with a made-up `?code=` value to test masking. curl's `[1-100]` URL globbing sends them quickly.
3. Search Tempo for `{ span.http.url =~ ".*<name>.*" }` (service is the GatewayClass name), and check Tempo, pod logs and gateway logs for the fake value: present nowhere, `code=***` present.
4. Say what stays deployed and how to remove it; the plain echo variant gives no application spans.

For application spans, enable `app.instrumented` in the hello world chart (source repo `hellowrld-app`) with the OTLP endpoint `http://logging-alloy.monitoring:4318` and a matching peer. Alloy must accept the test namespace: add a temporary NetworkPolicy in `monitoring` and tell the user it is not in Git. Call `/`, `/chain`, `/slow` and `/error` with a made-up `?token=`, then check one trace holds gateway and app spans, logs carry `trace_id` and `x-request-id`, and the token appears nowhere.
- Smoke test after rollout: POST one span to the Alloy service on `/v1/traces` over a port-forward, read it back from Tempo `/api/traces/<id>`, check `block_retention` on `/status/config` and the Grafana datasource `tempo` health. Say which real senders exist (gateway) and which do not (services without instrumentation).

## Rendering a published version

`helm pull` from the registry needs a login; to render what Argo CD will get, `git archive origin/main` the chart, `helm dependency build`, and `helm template -f` with the `valuesObject` taken from the rendered Application.

## Masking

- Choices live in `alloy.masking` (parent values under the subchart key, because the config is `tpl`-rendered in the Alloy subchart context). Personal data (e-mail, IP) stays off by default; the logging feature wants it retained with restricted access.
- Test rules in a real Alloy container: take the `loki.process` block from the rendered chart, feed made-up lines through `loki.source.file` into `loki.echo`, and assert per line, including lines that must stay unchanged (resource paths like `/Secret:<name>`, `postcode=`, `code=500`).
- `loki.echo` leaves values without spaces unquoted in `entry=`, so parse both forms or lines look missing.
- The terminal may redact `password=...` as `***` in printed output; assert inside the test script, not by reading the output.
- Comments inside the Alloy config land in a ConfigMap, and an example that looks like a secret fails the CI Trivy scan (KSV-0109). Run `trivy config --severity HIGH,CRITICAL` on the render before pushing.
