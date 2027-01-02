# Runner setup log (ITlusions, Dec 2026)

Windows host runner
- Machine: Windows 11 Pro, x86_64, Docker and git available.
- Release used: actions/runner v2.339.1, asset `actions-runner-win-x64-2.339.1.zip`.
- Registered at org scope `https://github.com/ITlusions` as `pandora-itl`, labels self-hosted, windows, x64, runner group Default.
- Registration output: "Connected to GitHub", "Runner successfully added", "Settings Saved".
- Status after `run.cmd` in the background: `online`, `busy=false`.
- Org runner list at the time: 0 runners before this one.

Org access
- Account role on ITlusions: admin. Org role "CI/CD Admin" assigned directly to the user.
- Token needed `admin:org` added via `gh auth refresh -s admin:org`. First two device codes did not complete; the third did, after the user approved on the device page.
- Plan on the org: Free. 2,000 included Actions minutes; the monthly quota was used up in this period.

Kubernetes (ARC) wrapper chart
- Repo: ITlusions/ITL.Helm.Charts, branch `feature/itlusions-actions-runner`, commit `2e62d12`, not merged.
- Path: `charts/itlusions-actions-runner/`. Dependencies: `gha-runner-scale-set` (alias `runners`) and `gha-runner-scale-set-controller` (alias `controller`), both 0.15.1, both gated by `enabled` flags. Controller defaults to off.
- Values: `runners.githubConfigUrl` (https only, schema-enforced), `runners.githubConfigSecret` (Secret name, required), `runners.controllerServiceAccount` (default `itl-runners-gha-rs-controller` in `actions-runners`), `scaleSetLabels` default `[self-hosted, linux, x64]`, min 0 and max 5.
- Verification: 14 render-level checks passed on the committed chart (see `scripts/verify_chart.py` for the reusable version). Not verified: an install on a real cluster, or registration with GitHub from the cluster.
- The wrapper's labels are Linux (`linux, x64`) while the Windows runner is labelled `windows`. Route jobs with the labels that match each runner.

Open items at the time of writing
- Windows runner persistence: needs the release's service script; not set up.
- Repo access: the runner group policy determines which repos can route jobs to `pandora-itl`.
- No workflow was run on the runner yet.
