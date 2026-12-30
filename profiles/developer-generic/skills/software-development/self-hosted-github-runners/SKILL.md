---
name: self-hosted-github-runners
description: Set up self-hosted GitHub Actions runners (Windows, K8s).
version: 1.0.0
author: Niels Weistra (nielsweistra), Hermes Agent
license: MIT
platforms: [windows, linux, macos]
metadata:
  hermes:
    tags: [GitHub, Actions, Runners, Self-hosted, Kubernetes, ARC, CI]
    related_skills: [helm-chart-authoring, github-auth, developer-agent]
---

# Self-Hosted GitHub Actions Runners

Register a self-hosted runner for a GitHub org (or repo) to avoid the Actions minute quota on private repos. Two targets: a Windows host, or a Kubernetes cluster through Actions Runner Controller (ARC).

## When to Use
- The org hits its included Actions minutes and the user wants to run CI elsewhere
- Registering an org-level or repo-level runner on a Windows machine
- Deploying an ARC runner scale set on Kubernetes (chart: `helm-chart-authoring`)

Public repos are risky: a fork pull request can run its own code on the runner. State that risk; if the user still wants it, apply the safeguards under "Findings from the ITL ARC setup" first.

## Prerequisites
- `gh` CLI logged in. Check: `terminal(command="gh auth status")`
- For org runners: the account must be an org admin, or hold an org role with runner permissions (e.g. "CI/CD Admin"). Check: `gh api user/memberships/orgs/<org> --jq .role`
- The token needs the `admin:org` scope. Without it, runner endpoints return 403 with a message asking for `admin:org`.

## Procedure
1. Confirm the scope. `terminal(command="gh auth status | grep -o 'admin:org[a-z_]*' | sort -u")`. Completion: `admin:org` is listed (plain `admin:org_hook` doesn't count).
2. If missing, refresh with device flow. Run it in the background, logging to a file, so the code is visible:
   `terminal(command="gh auth refresh -h github.com -s admin:org > /tmp/ghrefresh.log 2>&1", background=true, notify_on_complete=true)`
   Then `cat /tmp/ghrefresh.log` for the one-time code and URL. Give the user the current code. Codes expire, and an old code will not complete the login. Completion: `gh auth status` lists `admin:org`.
3. Check the org's runners: `gh api orgs/<org>/actions/runners --jq .total_count`. Completion: a number, not 403.
4. Get a registration token (valid about an hour): `gh api -X POST orgs/<org>/actions/runners/registration-token --jq .token`. Don't echo it into logs or commit it.

### Windows host runner
5. Find the latest release: `gh api repos/actions/runner/releases/latest --jq .tag_name`. Download `actions-runner-win-x64-<ver>.zip` from the release assets. Extract into a directory such as `D:\actions-runner`.
6. Register unattended:
   `./config.cmd --unattended --url https://github.com/<org> --token <token> --name <name> --labels self-hosted,windows,x64 --runnergroup Default --work _work --replace`
   Completion: the output ends with "Runner successfully added" and "Settings Saved".
7. Start it: `./run.cmd` (foreground). Run it in the background with `background=true`, and check with `gh api orgs/<org>/actions/runners --jq '.runners[] | "\(.name) \(.status)"'`. Completion: status `online`.
8. For persistence across reboots, install it as a service with the release's own service script (`svc.ps1` or the equivalent in the zip). Not verified on this host: the extracted zip had no `svc.cmd`. Check what the release actually ships before relying on it.

### Kubernetes runner (ARC)
9. Use the `helm-chart-authoring` skill and the wrapper chart described in `references/runner-setup-log.md`. Before pushing any chart change, run `python scripts/verify_chart.py <chart_dir>` from `helm-chart-authoring`. It includes the CI-parity checks (`helm lint --strict` and `helm template` with no values), which catch what the pipeline fails on. The wrapper does not bundle the controller. Install the ARC controller once per cluster first (`gha-runner-scale-set-controller` 0.15.1), then install one scale set per org or repo with the wrapper. The scale set finds the controller by cluster discovery; it does not need the controller's name in values.
10. Keep the wrapper free of hardcoded names: the scale set is named after the Helm release by default, and no org, namespace, or secret name lives in the chart. Pass those at install time.
11. The GitHub credential goes into a Kubernetes Secret, referenced by name in values. Never put it in values or git.
    - Preferred: a GitHub App. Secret keys `github_app_id`, `github_app_installation_id`, `github_app_private_key`. The App needs organization permission "Self-hosted runners: read and write" and must be installed on the org. It does not depend on one person's account and does not expire like a PAT.
    - Alternative: a PAT with key `github_token` and `admin:org`. It ties registration to that account.
    - On a first deployment, ship a setup page with the chart that does the full roundtrip (create App, install, write the Secret) with no copying or CLI steps; the user asked for zero manual intervention. Protect it with in-app OIDC (Keycloak), not oauth2-proxy. See `references/arc-app-roundtrip.md` (supersedes `references/arc-app-setup-page.md`).
    - Versions: this user requires everything on the latest release (libraries, base image, server, chart dependencies). Look them up (PyPI, Docker Hub, GitHub releases) before writing pins, fix deprecation warnings right away, and report anything left unpinned or unchecked.
12. Auto-registration needs no manual token step. The controller requests registration tokens from GitHub itself once it has a working credential. A scale set stays Pending with a 401 in the controller log only when the credential is wrong.

## Pitfalls
- App manifest: `hook_attributes` is optional, but when present its `url` is required. `{ "active": false }` alone fails with `"url" wasn't supplied`. For an App without webhook, leave the block out. This overrides older manifest examples in `references/arc-app-setup-page.md`.
- Exhausted included minutes do not fail over to self-hosted runners; `runs-on` has to point at them. One switch: `runs-on: ${{ vars.RUNNER_LABEL || 'ubuntu-latest' }}`, also in shared/reusable workflows.
- Labels: the runner registers with the labels you pass, and GitHub adds `Windows` and `X64` (capitalised) to the runner record. `runs-on` matching is case-insensitive, so both forms work.
- Org runners appear to workflows only when the repo has access through the runner group. Check the group policy in the org's Actions settings before expecting jobs to route.
- A runner shows `offline` whenever its process is not running. A background `run.cmd` ends at reboot or when the session closes.
- The "CI/CD Admin" org role grants runner management in the UI. The API still needs the token scope `admin:org`; the role alone is not enough.
- Device-flow codes are short-lived. If the approval page reports an error or the code expired, start a new `gh auth refresh` and use the new code.
- Piping `gh auth refresh` through `head` holds all output until exit, so the code never shows. Redirect to a file instead.
- On git-bash, native `helm`, `kubectl` and Windows Python can't open `/tmp/...` paths taken from `$TEMP`. Use `"$(cygpath -m "$TEMP")/file"`.
- A foreground `gh auth refresh` hits the 60-second tool timeout. Use `background=true` with `notify_on_complete=true`.

## Findings from the ITL ARC setup
- ARC 0.15.1 picks up an empty credential Secret that is filled later (listener within 30 s). No restart or nudge needed.
- Public repos need the runner group setting `allows_public_repositories`; on the free plan the only group is Default, so it applies to every public repo. Require approval for `all_external_contributors` and add an egress NetworkPolicy first.
- A NetworkPolicy blocking private ranges does not block services published on the public ingress IP. A runner pod passed the setup page's Traefik ipAllowList that way (hairpin), so test from a pod with the runner labels.
- gunicorn 27 on a read-only root filesystem needs `--no-control-socket`.

## Separating the Docker app from the Helm chart
The user wants the setup app kept apart from the chart. It now lives in its own repo, ITlusions/ITL.ActRunner.Setup (image `git.itlusions.com/itlusions/itl-actrunner-setup`); the chart only references the image. For its pipeline see the `itl-container-repo-pipeline` skill. How the split was done:
- `git subtree split --prefix=<chart>/setup -b <app-branch>` keeps the app's history. Then `git rm` it on a chart branch from develop, bump the chart version, and fix README and values comments.
- On Windows, commit before `git worktree remove` and `cd` out of the worktree first. A removal that fails with "Permission denied" can still empty the folder and lose uncommitted changes.
- Reading stored git credentials to discover repos on another host was denied by the user. Ask which repo to push to, or ask permission first.

## Verification
- Before a chart change is pushed: `python scripts/verify_chart.py <chart_dir>` (from `helm-chart-authoring`) passes, including the bare `helm lint --strict` and `helm template`.
- After a push: `gh run list --branch <branch> --limit 3`, then `gh run view <id> --log-failed` for any failure. Completion: the Lint, Security, and Package jobs are `success`. A green pipeline does not prove the chart installs on a cluster; the kind job was skipped on feature branches.
- `gh api orgs/<org>/actions/runners` lists the runner with status `online`.
- A trivial workflow in a private repo with `runs-on: [self-hosted, windows, x64]` (or the ARC labels) starts and completes. This is the strongest check; ask before creating test workflows in the user's repos.

## Files
- `references/runner-setup-log.md`: the concrete commands and results from the first Windows runner and the ARC chart work, for reuse.
- `references/arc-app-setup-page.md`: GitHub App manifest and setup page, oauth2-proxy flags, Keycloak login rules, and pitfalls from the chart work.
