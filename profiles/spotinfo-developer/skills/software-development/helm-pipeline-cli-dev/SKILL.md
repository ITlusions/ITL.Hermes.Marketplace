---
name: helm-pipeline-cli-dev
description: Use when changing helm-pipeline-cli. Test and rollout.
---

# Changing helm-pipeline-cli (ITlusions/ITL.Github, cli/helm-pipeline-cli)

- The managed Helm workflows call each other and pip install the CLI from `@main`, so a merge to main is live for every consumer, including `@latest` callers.
- Name branches `feat/...`, not `feature/**`: pushing `feature/**`, `hotfix/**`, develop or main makes CI create a tag and GitHub release.
- develop can lag main: trial-merge origin/main into a throwaway branch and rerun tests.
- No workflow runs the Python tests. Run them in a venv with `pip install -e .`, from `tests/`: `python -m unittest discover -s .`
- New test files need an entry in `tests/areas.yaml`; then `tag-tests` regenerates REGISTRY.md and `tag-tests --check` verifies it.
- Check workflow edits with `actionlint`.
- Real chart scans work on Windows: export HELM_REPOSITORY_CONFIG and HELM_REPOSITORY_CACHE to a scratch folder, then `security-scan chart <name>` in a directory holding `charts/<name>` (helm, trivy, kubescape on PATH).
- A test workload that passes level `high` also needs `runAsUser`, `runAsGroup`, `fsGroup`, `fsGroupChangePolicy` and `seLinuxOptions`, or Kubescape C-0013/C-0211 fail; run a passing control first so exit codes mean something.
- A `helm repo add` 403 line in scan output is non-fatal noise; judge by the exit code and the `security level` lines.
- For basic-chart regressions, run every chart in ITL.Helm.Charts with the main CLI and the branch CLI (two venvs) and compare exit codes; several fail on main already.
