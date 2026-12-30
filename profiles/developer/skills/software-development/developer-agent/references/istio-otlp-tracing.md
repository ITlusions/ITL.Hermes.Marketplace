# Istio sidecar tracing to an OTLP collector

- A collector Service port named `otlp-grpc` is not recognised as gRPC (Istio needs a `grpc-` prefix or `appProtocol: grpc`). The `opentelemetry` extension provider then sends HTTP/1.1 and every export fails: `rq_error` rises in `pilot-agent request GET clusters`, no sidecar span reaches the backend, and app spans point to a missing parent.
- Fix without touching the Service: use OTLP/HTTP in the provider (port 4318, `http.path: /v1/traces`).
- A sidecar span needs: the provider in `meshConfig`, a `Telemetry` naming it, injection, egress and collector ingress NetworkPolicies.
