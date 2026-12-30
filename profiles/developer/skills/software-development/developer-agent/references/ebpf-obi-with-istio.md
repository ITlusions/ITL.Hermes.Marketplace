# Combining OBI (eBPF) traces with Istio sidecar traces

Verified with otel/ebpf-instrument v1.0.1, Istio sidecar mode, Kubernetes 1.36.

## Settings OBI needs
- `ebpf.track_request_headers: true`. Without it, non-Go services never join an incoming trace.
- Label the OBI pods `sidecar.istio.io/inject: "false"` and keep memory requests small; check all DaemonSet pods are Ready before judging results.
- Add `url.query` to `attributes.select.traces.exclude`.

## What it shows
- HTTP/gRPC in and out (including HTTPS to object storage and calls between containers in a pod) and network databases; no time inside the app beyond queue/processing.
- Sidecars link the chain between services; OBI adds what a service calls itself. Run both.

## Procedure for a trial or regression test
1. Deploy OBI for one namespace with OTLP/HTTP to the collector; admit it in the collector's NetworkPolicy. Sidecar spans from tenant namespaces need their own ingress rule and a selector-scoped `Telemetry`.
2. Send requests carrying a generated `traceparent` and fetch each trace by ID: joined, sidecar only, or absent. Tempo search is not exhaustive, so totals from search mislead.
3. Test header position directly (port-forward, padding before and after `traceparent`).
4. Then confirm on real gateway traffic by aligning sidecar and OBI spans by start time.
5. Routes behind a login: do not take tenant credentials; use a temporary meshed client with an additive ALLOW policy, or existing authenticated probes.

## The 1 KiB header limit
OBI only finds `traceparent` in the first 1 KiB of a request. `ebpf.buffer_sizes.http` does not raise it. Gateway requests carry a long `authorization` token in front of it, so they never join.

Fix: an inbound sidecar EnvoyFilter that MERGEs `upstream_http_filters` into `envoy.filters.http.router`: a Lua filter that removes and re-adds `authorization`, followed by `envoy.filters.http.upstream_codec`. Upstream filters run after trace headers are injected, so the token lands behind `traceparent`, value unchanged. A normal HTTP filter runs too early.

## Measuring join rate without fooling yourself
- Test with real gateway traffic; test-pod requests carry no token and hide the limit.
- Blackbox probes call the public URL every minute and end up in any count; match on a known trace ID or align spans by time.
- Sidecar spans are named after the service but their `service.name` is the app label: match on span name, not service name.
- `resource.telemetry.sdk.language != nil` also matches Envoy spans; do not use it to select eBPF spans.
- Capture headers with tcpdump on `lo` in the pod netns and print only names, offsets and lengths.
