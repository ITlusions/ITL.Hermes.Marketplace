# Pod log stack: Alloy, Loki, Grafana

## Upstream sources
- Loki and Grafana: `oci://ghcr.io/grafana-community/helm-charts` (the `grafana/grafana` chart is deprecated).
- Alloy: `oci://ghcr.io/grafana/helm-charts`.
- Check the latest versions before pinning.

## Shape that works without object storage
- Check the cluster AND the deploying (infra/GitOps) repo first for existing logging, Grafana, object storage and Pod Security level; a Grafana bundled with kube-prometheus-stack is easy to miss and a wrapper would add a second one.
- Where a Grafana already exists, ship the bundled one with `grafana.enabled: false`, print the Loki datasource URL in NOTES, and add the datasource and SSO to the existing Grafana. Examples that use the bundled one must set `grafana.enabled: true`.
- Loki: `deploymentMode: Monolithic`, `singleBinary.replicas: 1`, and `write/read/backend.replicas: 0` (the chart refuses to render otherwise). `replication_factor: 1`, filesystem storage, tsdb v13 `schemaConfig`, compactor retention with `delete_request_store`. Disable gateway, canary, test and both caches.
- Alloy: DaemonSet using `loki.source.kubernetes` with a `spec.nodeName` selector. API tailing needs no hostPath, which `baseline` Pod Security (Talos) rejects.
- Datasource and push URL: build from the release name in a parent helper; both subcharts run the value through `tpl`.

## Pitfalls
- Override Alloy `rbac.rules`: the default grants cluster-wide read on Secrets. Keep pods, pods/log, namespaces.
- `rbac.clusterRules: []` produces invalid YAML; give it one minimal rule (nodes get/list/watch).
- An Alloy DaemonSet without a control-plane toleration misses the pods on tainted control-plane nodes; add the toleration or tell the user those logs are not collected.
- Tainted worker pools (e.g. batch or ETL pools) need their own Alloy toleration too; check the cluster's node pool definitions.
- The Alloy chart already sets `HOSTNAME` to the node name; adding it in `extraEnv` passes lint and template but the API server rejects the duplicate.
- Trivy: set Alloy pod and container securityContext (non-root UID 473, read-only root, `/tmp` emptyDir); disable Grafana `initChownData`.
- Grafana on an RWO volume needs `deploymentStrategy: Recreate`. Without `admin.existingSecret`, GitOps rendering generates a new password each sync.

## Hardening
Build these in from the start:
- Set `loki.sidecar.rules.enabled: false` when no ruler rules are used: the rules sidecar gives Loki's ServiceAccount read on every Secret in its namespace. Verify in the rendered Role, not only in Alloy's ClusterRole.
- Disable the API token with `loki.singleBinary.automountServiceAccountToken: false`; the pod-level setting overrides the ServiceAccount one. Check the rendered pod spec.
- Loki has no authentication: add a NetworkPolicy allowing Loki itself (all ports, for memberlist and gRPC), Alloy and Grafana on 3100, plus a values list for extra peers. Prometheus scraping needs an entry there. Check that the cluster's CNI enforces it; test an allowed pod, an unlabelled pod and a correctly labelled pod in another namespace.
- Mask credentials in a `loki.process` stage (`stage.replace`, only the captured group is replaced): Authorization headers, password/secret/token/api-key pairs, JWTs, URL passwords. Test with fake values and one normal line; it is a safety net only.
- Set CPU/memory limits (config-reloader too) and Loki ingestion limits.
- Anyone who can query the datasource sees every namespace; tenant separation needs Loki multi-tenancy. A private bucket gets its own key.

## High availability (default in `values.yaml`)
The user wants HA as the chart default, with the single replica on a volume as `examples/single.yaml`. A no-values render still works when bucket, endpoint, region and keys are all `${VAR}` placeholders filled from one Secret; document that Loki does not start without it. `extraEnvFrom` is not templated, so the Secret needs a fixed, overridable default name (say so, as an exception to the no-hardcoded-names rule). Do not add a PDB or topology spread to a single replica; a PDB requiring it up blocks node drains. Put an Alloy control-plane toleration in the defaults.
- `singleBinary.replicas: 3`, `replication_factor: 3`, storage `s3` with `bucketNames` chunks/ruler/admin, and `object_store`/`delete_request_store: s3`. Choose it at first install: switching from filesystem hides old logs.
- Storage settings: `${VAR}` in `loki.storage.bucketNames` and `loki.storage.s3`, `extraArgs: [-config.expand-env=true]`, `extraEnvFrom` a Secret.
- Upstream renders the monolithic PDB only when `singleBinary.podDisruptionBudget.maxUnavailable` is set; `enabled: true` alone gives none. Hard per-node anti-affinity is already the default; add a soft zone spread.
- Prove on kind with three workers and in-cluster S3 (`cgr.dev/chainguard/minio`, bucket directory created by an init container, `s3ForcePathStyle` and `insecure`): write marker lines, drain a node holding a Loki pod, then query the old marker and write and query a new one.

## Grafana login through Keycloak
- The bundled and an existing Grafana are separate: configure SSO on the one that is actually deployed. Follow the target org's pattern (ITL: client roles and realm file; another org may have platform realm roles plus a `KeycloakOIDCClient` and a scope-grant Job, since that CRD cannot set scopes or mappers).
- Set `role_attribute_strict: true` so a user without a role is refused.
- Test locally with Keycloak and Grafana containers, using the repo's own realm entries or rendered scripts and Grafana settings: one user per role plus one without.
- In the Python test harness force IPv4 (Docker Desktop's `::1` forward can hang), give every request a timeout, and clear the cookie `secure` flag for `http://localhost`.
- A hand-made service account that gets 401 on the admin API is missing what the chart's bootstrap job sets (for `client-admin-api:v2`: the feature flag, the `kc-admin-api` default scope, role and scope mappings); copy that job instead of guessing.
- A realm file with `${VAR}` secrets is only safe when the import job both sets the variable and enables substitution; check before anyone applies it.

## Choosing values per environment
- GitOps tools render without cluster access, so `lookup` returns empty. To choose by a node label, use a `pre-install,pre-upgrade` hook Job that reads the label, writes a ConfigMap and restarts the workload when the value changes; let Loki read it through `-config.expand-env=true` with a fallback (`${VAR:-default}`). Every example that overrides `extraArgs` or `extraEnvFrom` needs both too. A changed label applies at the next sync.

## Masking
- Subchart `tpl` sees the subchart's values, so settings used inside the Alloy config go under `alloy.<key>`. Put each mask stage behind a toggle plus an `extra` list; keep personal data (e-mail, IP) off by default when logs must keep it.
- Besides key/value pairs, cover OAuth login parameters in URLs and escaped JSON; exclude a preceding slash so Kubernetes resource paths such as `/Secret:<name>` are not masked.
- Test the rendered `loki.process` block in an Alloy container of the pinned version (`loki.source.file` into `loki.echo`) with fake values and must-keep lines. `loki.echo` leaves values without spaces unquoted, and terminal secret redaction can show `***` that Alloy did not write, so assert in the script.
- Trivy KSV-0109 also reads comments inside a ConfigMap; do not put secret-looking examples in the config.

- Generate log `stage.replace` and span OTTL rules from one helper (flags, prefix, value, suffix) so they cannot drift. Put `(?i)` outside the capture groups: a flag inside a group ends with that group.
- A span attribute holding only a secret (`password`, `x-api-key`) has nothing for a value pattern to match: delete it by key with `delete_matching_keys`, in resource, scope, span and spanevent contexts.
- To test spans without Tempo, send OTLP/HTTP JSON to the rendered pipeline ending in `otelcol.exporter.debug` (`verbosity = "detailed"`, `--stability.level=experimental`) and grep the container log for the fake values.

## Gateway access logs (Envoy Gateway JSON)
- Drop unwanted lines (successful synthetic probes) in Alloy with `stage.match` and `action = "drop"`, matching the user agent and status below 400 so failures stay visible; no gateway change is needed. A user agent can be faked, so document that and offer a toggle.
- Derive dataset or service type from the logged path with LogQL `label_format` and `regexReplaceAll`, guarded by `if contains`, because a non-matching path is otherwise returned whole.
- A custom gateway log format must keep the existing JSON key names, since dashboards parse them.

## Testing the pipeline and dashboard queries
Run the rendered `loki.process` block in the pinned Alloy (`loki.source.file` into `loki.write`) against a real Loki container on a shared Docker network, append fake lines after Alloy starts, assert exactly which lines are stored, then run every dashboard query through the Loki API with the Grafana variables substituted. Lint and render do not catch a bad LogQL expression.

## Scan findings
- Alloy takes a liveness probe (`alloy.alloy.livenessProbe`, `/-/healthy`); its config reloader has no probe settings. Give Alloy a deny-all-ingress NetworkPolicy.
- Expected kubescape findings to except with a reason: service account token (Alloy needs the API), `${VAR}` placeholders flagged as credentials, default namespace in CI renders, image signatures, egress rules that differ per cluster.

## Adding traces (OTLP through Alloy to Tempo)
- Extend the existing Alloy and bucket (Tempo under its own `prefix`) rather than deploying a second stack. A key-rotation Job must restart Tempo too before deleting the old key.
- A parent switch the Alloy subchart must see goes in `global.*`. Alloy `extraPorts` and Tempo `extraEnv` are not templated: put ports in an example file and `fail` when they are missing.
- Gate every added line so the render with the switch off is identical; prove it by diffing against the base branch render.
- Tempo S3 wants no scheme in `endpoint` (`${VAR##*//}` with `config.expand-env`); pass keys as `AWS_*` env vars so no credential field is in the ConfigMap. The `tempo` chart cannot render with a Jaeger receiver removed, bind them to 127.0.0.1.
- OTTL replaces the whole match: capture the prefix and write `$1***`. `alloy validate` does not prove the statements load; `alloy run` the otelcol part.
- `quay.io/minio/minio` and `minio/minio` no longer pull; use `cgr.dev/chainguard/minio`.

## Tempo 3.x metrics, generator and sampling
- Take metric names from `/metrics` of a running Tempo (`tempo_live_store_*`, `tempo_receiver_refused_spans` without `_total`); `tempo_discarded_spans_total` appears only after a discard (provoke with a tiny `ingestion.rate_limit_bytes`). The pod port is `prom-metrics`.
- The generator needs `metricsGenerator.enabled`, a remote write URL and `overrides.defaults.metrics_generator.processors`. The chart then mounts `/tmp` itself, so set `tempo.extraVolumes` and `tempo.tempo.extraVolumeMounts` to `[]`; lint and template accept the duplicate, only the API server refuses it.
- `otelcol.processor.probabilistic_sampler` in `proportional` mode writes `ot=th` to tracestate; `enable_tracestate_span_multiplier` on span_metrics and service_graphs then scales the metrics back up.
- Alloy percentage from env: `encoding.from_json(coalesce(sys.env("A"), sys.env("B"), "100"))` with optional `configMapKeyRef` entries in `alloy.alloy.extraEnv`; a hook Job writes the ConfigMap and runs `rollout restart` on the DaemonSet.
- Count kept traces by the delta of `tempo_distributor_spans_received_total` after `telemetrygen --traces N --child-spans 4`.

## Moving deploy-repo objects into the chart
- Prove it by rendering the old chart plus the deploy repo's objects and the new chart with the slim values, then compare object by object on (kind, name).
- Dashboard JSON holds `{{pod}}` legends: load with `.Files.Get` and `replace` placeholders (job = `<namespace>/<podmonitor>`), never `tpl`.
- PodMonitors: `podMonitors.enabled: auto|true|false` with `.Capabilities.APIVersions.Has "monitoring.coreos.com/v1/PodMonitor"`.
- A feature that becomes on by default must still work in every example: a filesystem example needs Tempo `backend: local`, `extraEnv: []`, `extraArgs: null`.
- A second release on one kind cluster needs another release name: Alloy's ClusterRole is cluster-wide.
- SPOTinfo/infra deploys a dev environment on any branch push; head commit needs `[no ci]`, then confirm with `gh run list -b <branch>`.

## Image pins and Grafana token
- The Loki and Alloy charts drop the tag when `image.digest` is set: for `tag@sha256` put the tag in `image.repository` (`grafana/loki:<v>`). A tag containing `@` gives Alloy an invalid version label. The Tempo chart takes `tag@sha256` in `tag`.
- With Grafana sidecars, set `automountServiceAccountToken: false`, add the projected token in `extraContainerVolumes` and mount it through `sidecar.<x>.extraMounts`, so only the sidecars hold a token. Prove on kind that a ConfigMap added later is picked up.

## CI coverage with SPOTinfo/github-actions
- `.ciconfig` `values-files` (repo-root paths) replaces the values of the render step only; it also becomes the kind-test default. `security-scan chart` always renders default values: optional parts are not scanned in CI. Run that command locally and compare the Kubescape report before and after editing `exceptions.yaml`.

## Proving it on kind
Label the namespace `pod-security.kubernetes.io/enforce=baseline`, run a pod that prints a marker, then query the marker through Grafana's datasource proxy (`/api/datasources/proxy/uid/<uid>/loki/api/v1/query_range`). Ready pods alone do not prove ingestion. Do the port-forward inside a Python script with `subprocess.Popen`, so it starts and stops with the check.
