# No-code tracing with eBPF (OBI) next to Istio sidecars

## What each method shows
- Sidecar: the request chain between services. No spans for app-originated HTTPS (object storage) and nothing inside the app.
- eBPF: adds the service's own outgoing calls (Spaces, Kubernetes API, localhost between containers) and a rough queue/processing split.
- Database spans only for network databases; a file database such as SQLite produces none. Check what each service really uses before promising queries.

## Trial setup
- One manifest, not in Git: own namespace, ServiceAccount, read RBAC (pods, services, nodes, replicasets), DaemonSet (`hostPID`, privileged, `/sys/kernel/tracing` mounted), ingress NetworkPolicy to the collector on 4318.
- Config: `discovery.instrument` by `k8s_namespace`, exclude `*envoy*` and `*pilot-agent*`, exclude `url.query` from traces.
- Set `ebpf.track_request_headers: true`; without it non-Go services (Python, Apache) never join an incoming `traceparent`.
- If the trial namespace has injection on (for a test client), annotate the agent pods `sidecar.istio.io/inject: "false"` (label), and keep memory requests small.
- Require all DaemonSet pods Ready and map them against the target pods' nodes before testing; a Pending agent looks like 'eBPF sees nothing' for the services on that node.

## Combining with sidecar tracing
- Add a `Telemetry` with a workload `selector` naming the tracing provider, leaving the existing namespace `Telemetry` untouched.
- Allow the app namespace into the collector on 4318.
- Header position limit: generic extraction scans only about the first 1 KiB, so a `traceparent` behind long headers (bearer tokens) does not link. Test with a `traceparent` placed early and after 1.5 KiB of padding, sent over a port-forward, and look each trace ID up in Tempo.
- Judge linking per service and per request path (count data requests with a parent); probes and health checks inflate 'joined' counts.
- Through the mesh not every request links, even with short headers. Treat eBPF as an optional extra, off by default.
