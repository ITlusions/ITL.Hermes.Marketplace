# ITL cluster: ARC controller install log (2026-12-24)

Session-specific detail. The procedure lives in SKILL.md; this file records what happened on one cluster.

## Cluster facts observed
- kube context `itl`, API at 10.99.100.11:6443.
- Nodes: itl-cp01, itl-cp02 (control plane), itl-w01, itl-w02. All Ready, Kubernetes v1.37.1.
- Helm releases already present there include argocd, cilium, cnpg-operator, external-dns, forgejo, headscale, itl-eso, and others. Don't touch them when installing runner charts.
- GitHub credentials already on the cluster: `forgejo/ci-github-app-credentials` (Forgejo CI's App, keys app_id, client_id, client_secret, pem, slug, webhook_secret). Do NOT reuse it for runners without the user's explicit approval. Two CI systems on one App is what the user rejected by default.
- ExternalSecrets: ClusterSecretStore `bitwarden-secretsmanager` is Valid and Ready. It is the likely route for the runner credential if the user wants it managed.

## Install that worked
```
helm --kube-context itl install arc-controller \
  oci://ghcr.io/actions/actions-runner-controller-charts/gha-runner-scale-set-controller \
  --version 0.15.1 -n arc-systems --create-namespace --wait --timeout 300s
```
Result: deployment `arc-controller-gha-rs-controller` 1/1 Ready. CRDs `autoscalingrunnersets`, `autoscalinglisteners`, `ephemeralrunners`, `ephemeralrunnersets` installed. Controller service account `arc-controller-gha-rs-controller`, which the chart's discovery finds.

## Still open at the end of the session
- No scale set yet. The namespace `itl-runners` does not exist, and there is no runner credential.
- The GitHub App for the runners was not created. The setup-page manifest submission failed (see SKILL.md Pitfalls), and the browser tool had no GitHub session.
- The Windows runner `pandora-itl` was deregistered from the org (count 0). Its folder `D:\actions-runner` could not be deleted while in use, and was left in place.
