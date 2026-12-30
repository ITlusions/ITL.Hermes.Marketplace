# Deploying a chart through an Argo CD deploy repo

## Default shape: a separate Application
The user does not want the app-of-apps chart, its `values.yaml` or the provisioning code extended for a new chart.
- Put plain manifests in their own folder (e.g. `k8s/<app>/`): the `Application` (in the Argo CD namespace, project `default`) with its own `valuesObject`, plus anything the existing platform needs.
- Add a datasource to an already running kube-prometheus-stack Grafana with a ConfigMap labelled `grafana_datasource: "1"`; this needs no change to the Prometheus Application.
- Document the manual `kubectl apply -f`, that nothing syncs the folder from Git, and the per-environment values to edit (bucket name, region, storage class).
- Bootstrap Secrets (registry login, API token) are created by hand; give the commands in the repo's docs.
- Do not publish-gate with a switch or add tests of provisioning code: not applying the manifest is the gate.

## Application
- Private OCI registry: Argo CD needs a repository Secret (label `argocd.argoproj.io/secret-type: repository`, `type: helm`, `enableOCI: "true"`) with a read-only token of its own, not the deployment PAT.
- If a CronJob restarts a workload, add `ignoreDifferences` for `kubectl.kubernetes.io~1restartedAt` with `RespectIgnoreDifferences`, or self-heal can revert it.
- A Secret that the chart deletes after use must not be recreated by automation.

## Check the target cluster's shape first
- Read the node pool definitions in the deploy repo for taints: a DaemonSet (log or metrics agent) without a matching toleration silently skips tainted pools.
- Compare the minimum node count per environment with the replicas that need separate nodes.
- Repo code does not prove live labels or Secrets; say which was read.

## Verify
- To run a few tests of a Poetry deploy repo locally, export the lock to requirements and install it in a `uv` venv of the Python version named in the export's environment markers; another version silently installs nothing. Use `pytest --noconftest` when conftest needs a live cluster.
1. Take `spec.source.helm.valuesObject` from the Application and `helm template` the real chart with it; this catches key mismatches between the repos.
2. `git diff --stat origin/main` shows only the new folder and docs.
3. State that PreSync hooks, registry login, datasource pickup and self-heal behaviour stay unproven until a dev deploy.
