---
name: helm-chart-authoring
description: Build Helm wrapper charts with schema and render checks.
version: 1.0.0
author: Niels Weistra (nielsweistra), Hermes Agent
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [Helm, Kubernetes, Charts, OCI, JSON-Schema, ITlusions]
    related_skills: [self-hosted-github-runners, developer-agent]
---

# Helm Chart Authoring

Build a Helm chart that wraps an upstream chart, then prove it renders with real `helm` output. Covers ITlusions chart repos (e.g. ITlusions/ITL.Helm.Charts) and any repo that follows the same layout.

## When to Use
- Creating a new chart under `charts/` in an ITlusions chart repo
- Wrapping an upstream chart (OCI or HTTP repo) with org defaults
- Adding `values.schema.json`, examples, or a README values table
- Verifying a chart before committing

Don't use for: one-off `helm install` commands on a live cluster. To deploy a chart through an app-of-apps repo (Argo CD Application, datasource, bootstrap Secrets), read `references/argocd-app-of-apps.md`.

## Prerequisites
- `helm` 3.8+ on PATH (OCI support). Check: `terminal(command="helm version --short")`
- `kubectl` is optional; verification needs no cluster.
- Git access to the chart repo.

## User rules (non-negotiable)
- In ITlusions repos, Chart.yaml `icon` is always the ITL logo from the website: `https://itlusions.com/assets/img/icon-512.png`. Older charts carry another brand's logo; do not copy it.
- All docs and comments are in English: README, values.yaml comments, NOTES.txt, examples, schema descriptions, Chart.yaml. The user said "All docs needs to be in english" after Dutch was used. Ignore older guidance that says to match the repo's language.
- Do not write Helm templates with `write_file` or `patch` onto a `.yaml` path: the YAML validator rejects files that start with Go-template syntax (`{{ }}`) and refuses both. Write the content to a `.tpl` file in scratch with `write_file` and `cp` it over the template. After one refusal, switch method.
- No hardcoded values in chart defaults: no org names, release names, namespaces, service account names, secret names, or URLs in values.yaml, templates, or Chart.yaml. The user said "No hardcoded values" and "The chart needs to be dynamic" after a version that hardcoded them.
- Derive values from `.Release`, upstream defaults, or cluster discovery. Leave required values empty and enforce them in values.schema.json. Examples use placeholders (`<org>`, `<secret-name>`).

- Before changing a deployed release, locate its chart, read the cluster ops docs repo (ITL.K8s), compare with live, then give advice and wait for approval. Upgrading may be the wrong answer: a release with no routes or traffic is better removed. See `references/live-release-and-merge.md`.
- No Cygwin tooling (`cygpath` and the like) on the Windows host; use Python, WSL or PowerShell.
- Make settings chart-native: defaults and per-environment choices live in the component chart's values, not in deploy-side env files or provisioning code, because the user wants configuration to come from the chart.
- Add a related capability (for example tracing next to logging) to the existing chart as a condition-gated dependency that reuses its agent and object storage, instead of creating a new chart or a second collector, because the user wants no separate instances. Start it off by default so existing installs do not change, and switch the chart default on when the user asks, with a working example that turns it off.
- Before pushing follow-up commits to a PR branch, check `gh pr view <n> --json state,headRefOid`: the user merges quickly, and commits pushed after the merge need a new PR.
- When bringing a feature from another organisation (e.g. chart security levels) into ITL repos, make no references to that organisation in code, config, docs, commits or PR text.
- A chart `docs/` folder uses numbered folders and `x.y-title.md` files (e.g. `docs/2-chart/2.1-chart-reference.md`) plus `docs/index.md`; diagrams follow the `docs-svg-diagrams` skill. Include a test report page (`x.y-test-report.md`): how each check ran, results, the commit each group ran on (tests not repeated after a change keep their old commit), and what was not tested.
- Do not leave the user waiting silently on CI or kind runs: say what is running and keep working.
- Delegate independent work (chart review, long checks) to subagents.
- Cloud resources a chart needs (buckets, keys) are provisioned Helm-natively by an opt-in hook Job in that chart, never deleted on uninstall; see `references/helm-hook-provisioning.md`.
- Never add AI markers ("AI generated code" comments, Co-Authored-By or "Generated with" lines) to code, commits, PRs or docs, even where the repo's existing files carry them.
- When asked not to trigger CI, put `[no ci]` in the message of every commit pushed, including an empty commit on a new branch (the head commit decides), then confirm with `gh run list -b <branch>`. State that those commits have no checks, and that a squash-merge message must drop `[no ci]` or the target branch skips CI too. When squashing a feature branch, confirm all commits are the user's, check the tree hash is unchanged, and push with `--force-with-lease`.
- A follow-up such as "make a new branch" or "check this" in a chart-to-deployment task can mean the deploy repo, not the chart repo: confirm the repo from context before creating, renaming or pushing, and never overwrite a branch that backs an open PR.
- In a deploy repo, keep a new chart Helm-native: a separate Argo CD Application outside the app-of-apps chart, with no additions to its values or to the provisioning code. See `references/argocd-app-of-apps.md`.
- When asked to explain first, or for advice only, give the plan or a recommendation (changes, checks, what is left out, decisions needed) and change nothing until told to start. Read-only lookups that ground the advice are fine.
- Questions about which tokens or Secrets exist are answered with names, namespaces and types only, never values; name the cluster or repo the answer comes from, since repo code does not prove live state.
- Open PRs only when asked and only for the repos named. State plainly whether anything live was touched; say up front that tests run in temporary local containers.

- Exception, on explicit request only: for a chart that replaces a live ITL release (e.g. `itlusions-traefik`), the user wants `values.yaml` to hold the values actually used, with per-instance overlays (`values-<instance>.yaml`). Take them from `helm get manifest`, keep secrets out, diff the render against live, and test `helm upgrade --reset-values` over the old release on kind.

## Procedure
1. Start from the local clone under `D:/repos/<repo>`. Read it with tools and do not ask for a URL. Branch from the PR target (`origin/develop` in ITL.Helm.Charts, which runs ahead of `main`) as `feature/<topic>`, and open the PR back to it. Never commit to `main` (pre-commit hook `no-commit-to-branch` blocks it). Use `git worktree add` when the clone sits on another branch or has untracked work, so that work stays untouched. Completion: `git log -1` in the worktree shows the target tip.
2. Pick the latest upstream chart version (`helm show chart`), then inspect its values before writing the wrapper:
   `helm show values oci://<registry>/<chart> --version <v>` and
   `helm pull oci://<registry>/<chart> --version <v> --untar` to read `templates/` for the keys it actually reads. Completion: every key you set is found in the upstream templates or values.
3. Lay out the chart (see `references/itlusions-helm-repo.md` for the house layout):
   - `Chart.yaml`: `apiVersion: v2`, dependencies with `alias`, `version`, `repository`, and a `condition:` per dependency.
   - `values.yaml`: commented in English, secrets as references by name only, never values.
   - `values.schema.json`: draft-07. Constrain URLs, enums, and integer ranges.
   - `examples/minimal.yaml` and `examples/full.yaml`.
   - `README.md`: what it does (and does not), motivation with the design choices and their trade-offs, install, how to connect and use it, values table, security, limits. Update it with every behaviour change.
   - `templates/NOTES.txt` if the chart is user-facing.
4. `helm dependency update <chart>`. Commit `Chart.lock`. The tarballs under `charts/` are git-ignored. Completion: `Chart.lock` exists and `git status` lists no tgz files.
5. Verify with the script: `python scripts/verify_chart.py <chart_dir> --namespace <ns> --expect-kind <Kind> --forbid <text>` (pick checks that fit the chart). The script runs the CI-parity checks first: `helm lint --strict .` and `helm template` with no values, then every `ci/*.yaml` profile, then each `examples/*.yaml`. Completion: `ALL PASSED`. Do not skip the CI-parity step; it is the one that catches what CI will fail on.
6. Check the schema rejects bad input (examples only prove the good path):
   `helm lint <chart> -f examples/minimal.yaml --set <key>=<bad value>` must exit non-zero.
7. Install on a disposable kind cluster (own `--kubeconfig`, so existing contexts stay untouched), apply the CRDs the upstream release requires, send real requests through every route type and profile you claim to support, then delete the cluster and `unset KUBECONFIG` (the terminal keeps the export, so later `--context` calls against real clusters fail with `context was not found`). Lint and render accept objects the API server rejects (e.g. Traefik Gateway `namespacePolicy: All` instead of `{from: All}`).
8. Scan every image you add with `trivy image`; a helper image with many CVEs can often be replaced by one already in the chart.
9. Merge the current target branch into the feature branch first (a stale branch runs checks for charts it never touched). Commit, push, open the PR and read `gh pr checks` until green. State what was not tested. Don't merge without the user's say-so.

## Pitfalls
- `helm dependency update` can fail on an unrelated stale repo index in the default Helm repo config (e.g. a missing `istio-index.yaml`). Workaround: point `HELM_REPOSITORY_CONFIG` and `HELM_REPOSITORY_CACHE` at a fresh temp directory with an empty `repositories.yaml`. This isolates the update and leaves the global config alone.
- Upstream charts that look up a live controller (e.g. ARC's `gha-runner-scale-set`) fail `helm template` with "No ... deployment found using label". This is expected: `helm template` has no cluster. The CI pipeline runs `helm template` with no cluster, so `values.yaml` must set the controller reference to a placeholder for CI to render. Use placeholders only (`example-...`), never the real controller name, and document that real installs must override them. `helm install` on a disposable kind cluster is the real test.
- CI runs `helm lint --strict` and `helm template` with NO values. A chart that passes with `--set` can still fail in CI when `values.yaml` has empty required fields. Always run the bare check (scripts/verify_chart.py does this).
- Verified on a kind cluster (Kubernetes v1.35) with the ARC controller 0.15.1: discovery finds the controller and the AutoscalingRunnerSet is named after the release. A dummy GitHub token gives a 401 in the controller log, which is the expected result without a real token.
- Before another repo can consume a new chart it must be published: read that repo's publish workflow for the source branch, enable variable and registry. A publish triggered from `main` means feature → `develop` → `main`, and the release carries every other merged change.
- ITL.Helm.Charts publishing: a changed chart needs a version bump only if `chart/<name>/v<version>` is already tagged (`git ls-remote --tags origin`), otherwise publish refuses. CI and release discovery skip several charts (see the "Skipping charts/..." lines in the "List changed charts" job log), so green PR checks do not cover them; lint and template those locally.
- A CI `kubeconform` step ending with `Invalid: 0` and `Errors: N` on schema downloads is a network failure, not a chart defect; rerun with `gh run rerun <id> --failed`.
- Copying a chart to another org's repo: rename the chart and every helper prefix, use that repo's icon convention, grep for leftover org names, rerun the verify script, and check whether a branch push triggers CI there or only a PR does.
- `helm lint` prints "[WARNING] chart directory is missing these dependencies" until `helm dependency update` has run. Run it first.
- A `helm install --wait` killed by a tool timeout leaves the release pending and later upgrades fail with "another operation is in progress"; run long kind test scripts as background jobs. A timed-out script can also keep running and delete the cluster under a retry, so use a fresh cluster name and kubeconfig when retrying.
- Unattended (kanban) runs block `docker rm/stop/restart`, `execute_code` and the browser. Design tests that use new container names and wait instead of restarting, do not hide the blocked commands inside a script, and report the leftover containers.
- To prove Loki retention, query the bucket with a fresh Loki instance after the chunk objects are gone: the instance that ran during deletion keeps returning the old lines from cache.
- `required` accepts an empty list or map, so guard a required collection with `if not ... fail`, and render the empty case to prove it.
- `helm lint` exit code is the truth. Piping through `tail` hides failures; check `$?` or the script's exit code.
- Git on this Windows host: `git worktree add /d/repos/...` gets resolved as `D:/d/repos/...`. Pass native `D:/repos/...` paths to git worktree commands.
- Shell heredocs with `python -` pass through the approval layer as "script execution". Writing the script to a file and running it is cleaner; the bundled `scripts/verify_chart.py` does this.
- Keep the README and inline comments in English, even when the target repo is Dutch (ITL.Helm.Charts is Dutch). The user corrected this explicitly.
- Apps that refuse to start on a non-loopback bind until an auth provider is configured (fail-closed) need their auth values empty by default. `helm template` with no values still renders, because the refusal happens at runtime. Document in the README that the pod stays down until the auth values are set, and give a `examples/<auth>.yaml` that sets them with placeholders.
- A chart pinned to a tag and digest needs both to match the same manifest. Look up the digest from the registry manifest for that tag (`docker-content-digest` header), not from the image's latest tag.
- Both `helm lint` and `helm template` run through the pipeline's security step with no `--set`. If the chart needs values to render, CI fails even when local checks with `--set` pass.
- `helm lint` on a chart with `setupPage`-style conditional blocks: a schema `if/then` that requires fields when a switch is on must still pass with the switch off. Test the default (off) path with the same lint and template commands as the on path. An `issuerUrl` pattern of `^https://` rejects the empty default, which broke every install with the feature off.
- Config-file input to oauth2-proxy and similar sidecars: check the flags with `docker run --rm <image> --help` before writing args. Confirm the image's runtime user and write path too; read-only root filesystems need a writable mount.
- Verify render checks against the field that actually renders. For an AutoscalingRunnerSet the name is at `metadata.name`; `spec.runnerScaleSetName` is absent when unset. A wrong assertion gives a false FAIL.
- Kind test clusters: create one with a clear name, use it, delete it with `kind delete cluster --name <name>`. Don't touch the user's other clusters (itl-controlplane, local-dev, kind-local were present on this host).

- Helm 4 `lint --strict` fails dependency-only wrapper charts with `templates/: directory does not exist`; Helm 3 passes them. Re-lint with a Helm 3 binary before calling it a chart defect.
- The Istio repo `istio-release.storage.googleapis.com/charts` is retired (403). Use `https://blob.istio.io/istio-release/charts`.
- To audit many clones without touching them, copy the `git ls-files` output of every repo into one scratch tree (keeps cross-repo `file://` deps), `helm repo add` all HTTP dependency URLs into an isolated config, then build with `--skip-refresh`.
- ITL.Helm.Charts CI runs `helm dependency build` without `helm repo add`, so an `https://` dependency repository fails the lint job. Use the upstream `oci://` registry when one exists.
- An accepted Trivy or kubescape finding goes in `charts/<name>/exceptions.yaml` (`trivy.misconfigurations` with `id`, `statement`, `owner`, `expires`, `request`; `kubescape` with `postureExceptionPolicy` entries, copy an existing chart). Quote values containing ` #` (`request: "PR #1"`), because YAML drops the rest as a comment. After the push, download the CI security artifact and check which findings remain and that exceptions show as active. Tell the user which findings were accepted, and the owner and expiry you chose.
- `helm template` can exit 0 and still print `Error: 'error converting YAML to JSON ...'` inside a manifest, because upstream charts pipe includes through `fromYaml`. Grep the output for `Error:`.
- Pass chart and values paths to `helm` in native form (`C:/...`); a `~/...` or `/c/...` path is read as a repo reference and fails with `repo not found`.

- WAF sidecars (`owasp/modsecurity-crs`): the image defaults break real apps. `MODSEC_REQ_BODY_NOFILES_LIMIT` is 128 KiB whatever `MODSEC_REQ_BODY_LIMIT` says, CRS allows only GET/HEAD/POST/OPTIONS, unknown content types get 403, and audit log parts include Authorization and Cookie headers. Probe the image with `docker run` (PUT/DELETE, a 200 KB JSON body, git/gRPC content types, grep the logs for a fake token) before trusting attack-only tests.
- Images that start as root and drop privileges (s6-overlay, gosu) break under `capabilities.drop: [ALL]`; add back CHOWN, DAC_OVERRIDE, FOWNER, KILL, SETGID, SETUID and grep the pod log for `Operation not permitted`. A container without probes reports Ready while its services fail, so Ready alone proves nothing.
- Before changing a chart's ports, env or startup, run the target image with `docker run` and read its entrypoint and config code; a newer release may configure a listener only through its config file, which needs an init container to write it.
- Set `readOnlyRootFilesystem: true` on every container, init containers included, with `emptyDir` mounts for `/tmp` (and `/run` for s6 images), because the CI Trivy scan blocks on KSV-0014. Re-run the kind install after adding it.
- A second container started from a supervised image on a shared volume can re-read saved run state and start a duplicate of the first service; run its binary directly as `command` (which also lets it run non-root with no capabilities), then check its process list.
- Test a NetworkPolicy from both an allowed and a denied pod to every port; the allowed request proves the denied timeout is the policy and not a dead service.
- For a Hermes Agent chart, or any split of an agent's web UI from its worker, read `references/hermes-agent-chart.md`.
- Traefik plugins: `experimental.abortOnPluginFailure` is false upstream, so a failed download leaves a Ready pod that answers 404 on every route using the plugin. Set it to true and test with a nonexistent plugin version.
- Reviewing a PR in a shared worktree: note the head SHA at the start and recheck it before reporting; another session can commit mid-review. Test a fixed revision with `git archive <sha>` into scratch.

## Deploying and platform dependencies
- Details on upgrading a live release, checking live realm state, and merging or cleaning up branches: `references/live-release-and-merge.md`.
- Lint and render do not prove a chart runs. After a deploy, check pod status, the certificate, and the HTTP routes.
- The user prefers platform objects a chart depends on (e.g. Keycloak realm roles) to be declared in the owning platform chart rather than only clicked in a console. ITlusions realm roles: `charts/itlusions-keycloak/files/realm-config/itlusions-shared.yaml`, under `roles.realm`. Membership stays manual.
- A committed change or open PR is not live. Say so plainly.
- Before upgrading a shared release such as Keycloak, compare the target branch with live state (rendered manifests, and the realm itself; the `keycloak-realm-config` ConfigMap can be stale). An upgrade ships all drift, not only your change. Report it and get approval first.
- Verify that a required role or secret exists before telling the user an endpoint is ready for login.
- A disabled or rejected admin/breakglass account is a finding to report. Do not re-enable it or hunt for other admin credentials.
- Put multi-line in-pod or API logic in a script file; large inline heredocs can be blocked by the command parser.
- "Continue with the chart" requests: find it with session_search, then check repo and cluster state before acting. Pass `--context` / `--kube-context` explicitly, since no current context may be set.

## CVE triage
When a chart security scan failed, or when asked which CVEs can be fixed, follow `references/cve-triage.md`: scan each candidate newer image before calling a CVE fixable.

## Verification
- `scripts/verify_chart.py` exits 0 and prints `ALL PASSED`.
- `helm lint` passes for each example and fails for the bad-input case in step 6.
- The rendered output contains the expected kinds and no secret values.

## Files
- `references/chart-review.md`: read when asked to review an existing chart.
- `references/helm-hook-provisioning.md`: read when a chart must create cloud resources or Secrets itself.
- `references/logging-stack.md`: read for log collection or Grafana/Loki/Alloy charts.
- `references/traefik-and-waf.md`: read for Traefik wrapper charts, Gateway API, or adding a WAF.
- `references/deploying-and-keycloak-access.md`: read when a Keycloak role gate returns 403, or a console change must go through the user's signed-in browser.
- `references/itlusions-helm-repo.md`: repo layout, existing charts, pre-commit hooks, branch rules.
- `references/keycloak-client-onboarding.md`: read before proposing or adding a Keycloak client, role, group or login restriction.
- `scripts/verify_chart.py`: lint and render every `examples/*.yaml`, check expected kinds, and forbid text in the output.
