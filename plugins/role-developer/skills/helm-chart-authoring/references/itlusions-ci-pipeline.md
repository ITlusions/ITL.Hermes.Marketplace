# ITlusions Helm CI pipeline (ITL.Helm.Charts)

Facts observed on 2026-12-24 from `gh run view --log-failed` and the reusable workflow source.

## Layout
- Caller: `.github/workflows/helm-chart-ci.yml`. It runs on push to `main`, `develop`, and `feature/**`, and on PRs to `develop` and `main`.
- It calls `ITlusions/ITL.Github/.github/workflows/_managed-helm-pipeline.yml@latest`.
- Default profiles input: `[{"name":"basic","values":"values.yaml"}]`. The `basic` profile lints and renders `values.yaml` with no `-f` and no `--set`.
- Kubernetes version for the test profile: `1.36.4`.

## Jobs that matter
- `Lint and render`: runs `helm lint --strict "$CHART_PATH"` with no overrides. Any schema `required` field that is empty in `values.yaml` fails the job.
- `Security <chart>`: `_managed-helm-security.yml`. Runs `security-scan chart <chart>`, which calls `helm template` and then Trivy and kubescape. A render error stops the scan. Values come from the chart itself; the same no-values rule applies.
- `Package chart`: runs after lint.
- `Install and test in kind`: matrix scenario. It was `skipped` on feature branches. A green run does not prove the chart installs on a cluster.
- `Secret scan (repository)`: gitleaks over history.

## What blocks
The thresholds are constants in `ITL.Github` `cli/helm-pipeline-cli/src/helm_pipeline/security/`; read them there before quoting them.

| Scan | Severity | Effect |
|---|---|---|
| Trivy config | HIGH, CRITICAL | blocks |
| Trivy image, fix available | CRITICAL | blocks |
| Trivy image, fix available | HIGH | reported only |
| Kubescape | critical | warning only |

A chart can switch a scanner off in its `.ciconfig` and accept findings in `exceptions.yaml`. None of these scans covers agent behaviour or egress; do not read a green run as covering an AI workload.

## Security levels
Levels stack: 1 `basic` < 2 `standard` < 3 `high` < 4 `high+ai`, written as number or name. An admin minimum in the chart repo's `security/security-profiles.yaml` and a `security-profile` annotation in `Chart.yaml` (can only raise it) give the effective level, enforced by `security-scan chart`. `standard` hardens every container, `high` adds no SA token, seccomp and default-deny in and out, `high+ai` adds `ai-act.*` metadata and a SPIFFE ID, which proves presence only, not behaviour. Read `security/profiles.py` and `profile_checks.py` for the exact controls, and check the support is merged to `main` before calling it enforced.

When asked about a mechanism that is not in the ITL repos, search the sibling org repos before answering that it does not exist, because the stacks share concepts but not code. ITL output carries no other brand's name.

## Flaky lint failure
A kubeconform `failed downloading schema` error is a network timeout, not a chart defect: `gh run rerun <run-id> --failed`.

## Reading a failed run
```
gh run list --branch <branch> --limit 5
gh run view <run-id> --log-failed | grep -E "ERROR|error" | head -20
gh run view <run-id> --json jobs --jq '.jobs[] | "\(.name): \(.conclusion)"'
```
Read `--log-failed`, not the step name. The `UNKNOWN STEP` label in the output is normal for this reusable workflow.

## Reproduce locally, exactly as CI does
Use `scripts/verify_chart.py`, which runs the bare checks first. Or by hand:
```
helm lint --strict <chart_dir>
helm template ci-test <chart_dir>
```
Use no `-f` and no `--set` for the bare check. Local runs that add `--set` hide the failure that CI reports.

## Charts with a CI profile
`charts/itlusions-keycloak/ci/itlkc01-values.yaml` and `charts/itlusions-actions-runner/ci/basic-values.yaml` exist as named profiles. The reusable workflow reads profiles from its `profiles` input, which the caller sets. The default caller does not use them, so `values.yaml` must work on its own. The profile files are still useful as a second check, and `verify_chart.py` runs them.

## Verified on
- ITL.Helm.Charts `feature/itlusions-actions-runner` (2724473): the Lint, Security, and Package jobs pass on the placeholder `values.yaml`. Install in kind was skipped.
