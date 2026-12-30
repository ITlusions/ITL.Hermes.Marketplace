# ITlusions Helm chart repo (ITlusions/ITL.Helm.Charts)

Layout
- `charts/<itlusions-name>/`: one chart per directory. Examples: `itlusions-hellowrld` (minimal ConfigMap, CI end-to-end test), `itlusions-argocd` (wrapper around upstream argo-cd with OIDC and RBAC), `itlusions-keycloak`, `itlusions-openfga`, `itlusions-actions-runner` (wrapper around ARC).
- `clusters/`: cluster-level config. Keep chart work out of it.
- `.github/`: CI. `renovate.json`: dependency bumps. `.gitleaksignore`: reviewed false positives only.

Per-chart files seen in the repo
- `Chart.yaml`, `values.yaml`, `values.schema.json`, `README.md` (values table), `examples/minimal.yaml`, `examples/full.yaml`, `templates/`, `.ciignore` (skip-list for CI discovery; exclude a chart only with a comment saying why).

Pre-commit (`.pre-commit-config.yaml`)
- `no-commit-to-branch` blocks commits to `main`.
- `trailing-whitespace` (markdown line breaks allowed), `end-of-file-fixer`, `mixed-line-ending --fix=lf`, `check-yaml`, `check-toml`.
- Local hook `helm-lint`: `chart-pipeline lint-all` (from the ITL.Github helm-ci package) on `^charts/`.

Conventions
- Feature branches: `feature/<topic>`, PRs into `develop` (recent merges show `Merge pull request #N from ITlusions/develop`).
- Older charts have Dutch comments and READMEs. Write new and changed text in English.
- Chart versions: bump `version` in Chart.yaml on any change that ships. Values-only changes are noted in the values header comment when no bump is intended.
- Commit `Chart.lock`; `charts/*/charts/` is git-ignored.

Known upstream charts used as wrappers
- Argo CD: `argo-cd` 10.19.1 from https://argoproj.github.io/argo-helm (HTTP repo).
- GitHub ARC: `gha-runner-scale-set` and `gha-runner-scale-set-controller` 0.15.1 from `oci://ghcr.io/actions/actions-runner-controller-charts`. The scale-set chart reads `githubConfigSecret` (name of an existing Secret with `github_token`), `controllerServiceAccount`, `minRunners`, `maxRunners`, `scaleSetLabels`, `runnerGroup`.
