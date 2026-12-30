# Runner removal (Windows) and ARC install on a cluster

Session of 2026-12-24. Commands are the ones that worked.

## Windows runner: remove
```
gh api -X POST orgs/ITlusions/actions/runners/remove-token --jq .token
cd /d/actions-runner && ./config.cmd remove --token <token>
gh api orgs/ITlusions/actions/runners --jq .total_count    # expect 0
```
Stop the processes from PowerShell (the bash `taskkill //F` form failed):
```
powershell -NoProfile -Command "Get-Process Runner.Listener,Runner.Worker -ErrorAction SilentlyContinue | Stop-Process -Force"
```
Then delete the folder from a shell whose working directory is outside it. Use `rm -rf` or
PowerShell `Remove-Item -Recurse -Force`. A PowerShell delete needs approval in this setup.

## ARC controller on a cluster
Install once per cluster, from the OCI chart, pinned:
```
helm --kube-context <ctx> install arc-controller \
  oci://ghcr.io/actions/actions-runner-controller-charts/gha-runner-scale-set-controller \
  --version 0.15.1 -n arc-systems --create-namespace --wait --timeout 300s
```
Verify:
```
kubectl --context <ctx> -n arc-systems get deploy,pods
kubectl --context <ctx> get crd | grep actions.github
```
Expect `arc-controller-gha-rs-controller` at 1/1 and the four `actions.github.com` CRDs
(autoscalingrunnersets, autoscalinglisteners, ephemeralrunners, ephemeralrunnersets).

## Checking for a credential without printing it
List only the key names of a Secret:
```
kubectl --context <ctx> -n <ns> get secret <name> -o jsonpath='{.data}' \
  | python -c "import sys,json; print(sorted(json.load(sys.stdin)))"
```
Never print the values. The `forgejo` namespace holds a GitHub App credential for Forgejo CI
(keys app_id, client_id, client_secret, pem, slug, webhook_secret). Do not reuse it for another
system without the owner's approval.

## Cluster facts observed (itl context)
- Four nodes, Kubernetes v1.37.1. CI tests against 1.36.4, so the two differ.
- Helm and Argo CD manage most namespaces; `external-secrets` with the `bitwarden-secretsmanager`
  ClusterSecretStore is available for Secret delivery.
