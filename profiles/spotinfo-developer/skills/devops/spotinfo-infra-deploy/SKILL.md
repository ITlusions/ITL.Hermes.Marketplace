---
name: spotinfo-infra-deploy
description: Use when deploying or extending SPOTinfo/infra with make.
---

# SPOTinfo infra deploy

For `SPOTinfo/infra`: running `make` against a DigitalOcean dev cluster and adding components to it.

## Before running make

1. Run it from a clone on the WSL native filesystem, in the user's tmux session (`tmux send-keys`, read with `capture-pane`), and watch the PID with a background `tail --pid` and notify. Native Windows has no `make`.
2. Check `doctl kubernetes cluster list` against `CLUSTER_NAME` in `.env.dev`. An existing name is updated in place, and other people's dev clusters and test/acc/prod share the account. Ask before creating, updating or deleting, because it costs money.
3. Push the branch first: ArgoCD deploys the checked-out branch from GitHub.
4. `.env.dev` is loaded and exported by the Makefile, so it overrides the shell and keyring.
5. In WSL, make sure git can authenticate to github.com without a prompt (`gh auth setup-git`) and that `~/.local/bin` is on PATH in non-interactive scripts.
6. A git credential helper in WSL may point at a Git install path that does not exist and then prompt for a username; check `git config --get-all credential.helper` and confirm with `GIT_TERMINAL_PROMPT=0 git ls-remote`.

`make` = `check`, `cluster`, `test`. `make cluster` alone redeploys without the checks. Secret sources (keyring, KeePass, pass) and testing them: `references/secret-sources.md`.

## Pitfalls

- A cluster previously deployed from another branch can fail with an app `Unknown` and a resource reported as not synced. Read `.status.conditions` of the Application for the real error: a changed pod template in a Job whose name stayed the same fails with `field is immutable`. Delete the completed Job on the dev cluster, or put a hash of the spec in the Job name.
- Compare against `.status.history[].source.targetRevision` to see which branch the cluster ran before.

For Envoy Gateway or gateway-resource upgrades, read `references/gateway-upgrade.md`.

## Adding a component

- Deploy it as an Application template in `k8s/charts/spotinfo-applications` behind an `enabled` value that `src/main.py` switches on for dev, not as a hand-applied manifest: the user wants `make cluster` to do everything with no manual steps.
- Create its Kubernetes Secrets in `src/provisioning/app_secrets.py` from values the provisioning already has, before `deploy_app_of_apps`. Do not rely on adding new Bitwarden entries. Say when a reused token is broader than needed.
- Keep component settings Helm-native: defaults and per-environment choices belong in the component's own chart values, not in `.env.<environment>` variables or `src/settings.py`, because the user wants configuration to come from the chart. Per environment, the chart picks by the `environment` node label.
- Put component defaults, dashboards, datasources, monitors and network rules in the wrapper chart; `spotinfo-applications` carries only the enabled flag, chart source and version range, namespace and per-cluster values (bucket, region, peer namespaces), because the user wants as little defined in infra as possible.
- Before passing a `values` map through into an Application's `valuesObject`, check which top-level keys the template already writes (for example `networkPolicy`): the same key twice in one YAML map is an error or silently drops one. Render the Application with a loader that rejects duplicate keys.
- When objects move from infra into a chart, do not push the removal to a branch a cluster follows until that chart version is published: Argo CD prunes them at once. Prepare it on a separate branch.
- A setting that needs a new chart version: change `SPOTinfo/helm-charts` (branch from `develop`, bump the version, open the PR) and do not merge without approval, because merging to `main` publishes. A release is a `develop` to `main` PR titled `release: develop to main`; check what else `develop` carries, then after the merge wait for `Helm Chart CI` on `main` and the `Helm Publish` run it triggers, and confirm the tag with `doctl`. Until it is published, a temporary pass-through value in the Application's `valuesObject` can carry the setting; remove it when raising the version, since it overrides the chart. After publishing, move the deploy repo over at once and run `make cluster`, because a cluster on a version range upgrades immediately while its old objects still exist.
- Extend the component that already runs (same chart, agent and object storage) instead of adding a second chart or instance, because the user wants no duplicate deployments. State the coupling risk, such as a trace burst hitting log collection, and size limits for it.
- The user wants new releases from the registry deployed automatically: set the Application's `targetRevision` to a quoted semver range (`"0.*"`), which ArgoCD resolves against the OCI tags. Say that every published release then reaches every enabled environment, including data-deleting changes, and that a fixed version holds one back. Verify the resolved `.status.sync.revision` on the live app.
- Private OCI charts need an ArgoCD repository Secret (`type: helm`, `enableOCI: 'true'`) in `operators`.
- A chart that provisions cloud storage needs a per-cluster name (include `cluster_suffix`), otherwise all dev clusters share one bucket.
- Verify a reused token read-only first (API GET, `helm pull` with a temporary `HELM_REGISTRY_CONFIG`) and `helm template` the published chart.

## Verify

Run ruff, mypy and the new unit tests (`-n0 --noconftest --no-cov` with `ENVIRONMENT=dev` skips the cluster fixtures), and `helm template` with `--set argoWorkflows.s3.bucketName=x`, which the chart schema requires. State that the cluster rollout is unverified until `Deployment success` appears in the log.

To prove a published chart release is picked up by itself, wait a few minutes without annotating or running `make`, then read `.status.sync.revision`.

On a cluster already deployed from the branch, a push that changes only templates or files under `k8s/charts` is picked up by ArgoCD without `make`: annotate `spotinfo-applications` with `argocd.argoproj.io/refresh=normal`, wait for the rollout, then check the live config. Say that `make` was not run. A changed value in `values.yaml` (chart version included) may not arrive: `apps.py` copies the merged values into the app's `valuesObject`, which wins over Git. Check `.spec.source.helm.valuesObject` of `spotinfo-applications` for the key; if it is there, run `make cluster`. New keys absent from `valuesObject` do arrive by push. Provisioning changes in `src/` always need `make cluster`.

After a rollout, verify the component end to end, not only Argo CD health; for logging see `references/logging.md`.

Commits carry `[no ci]`, so required checks do not report on the PR until someone triggers them; say so instead of triggering a deploy-and-test run unasked.

## Testing gateway changes on kind

- Install `oci://docker.io/envoyproxy/gateway-helm` at the version in values, `helm template -s` the real gateway, policy and route templates, and serve a static JWKS from a Service named `spotinfo-keycloak-service` in `auth`, so the SecurityPolicy applies unchanged without Keycloak.
- Take Envoy defaults (access log format, router options) from `/config_dump` on admin port 19000, not from docs.
- Envoy Gateway suppresses Envoy headers, so a URL rewrite leaves no `x-envoy-original-path` and the access log records the rewritten path unless the gateway sets the header before routing.

## Trials on the dev cluster

- Keep a trial in one temporary manifest, delete it afterwards and verify nothing is left (namespace, cluster RBAC, NetworkPolicies, objects added in other namespaces, pods healthy).
- Keep setup, test and cleanup in separate tool calls, because one long script hits the call time limit partway.
- Tenant routes need a login; do not take a tenant's credentials from cluster secrets. Call from a temporary meshed pod allowed by a temporary `AuthorizationPolicy`, and say the gateway was not in the test.
- Comparisons of methods: give pros and cons and one pick, and separate what was measured here from what the documentation claims.

For eBPF tracing and combining it with sidecar spans, read `references/ebpf-tracing.md`.

## PR and handoff

- End each feature with one branch. A temporary side branch (made to keep a live-tracked branch untouched) is merged back into the feature branch and deleted, local and remote, because the user wants no duplicate branches.
- After the branch's scope changes, update the open PR's title and description so tested and untested claims match the head commit.
- When asked to add missing points to an issue, append a dated section to the existing body (keep the original text and checkboxes): current state, extra tasks as checkboxes, open decisions. Do not invent hour estimates.
- To check logs for leaked secrets, run the value match and the pattern scan from the `security-audit` skill, and record findings on the feature issue without values or raw lines.

- Acceptance criteria often sit on the parent feature, not the implementation issue (`gh api repos/<org>/<repo>/issues/<n>/parent`); report each as met, partly or not, with what was actually checked, and flag values that differ from the ticket's proposal.

- Update `CHANGELOG.md` under `**NEW_RELEASE**` (English) before ticking the PR template checkbox.
- Fill the repo's Dutch PR template in one markdown block, with a `[no ci] <Dutch summary>` title. List what was tested, what was not, and any manual step taken on the test cluster.
- Under `Taak`, write `Onderdeel van #N` instead of `Closes #N` when the change covers only part of the issue (for example dev only), because GitHub closes it on merge.
- New documentation pages are in English; run their commands with throwaway values before presenting them.
