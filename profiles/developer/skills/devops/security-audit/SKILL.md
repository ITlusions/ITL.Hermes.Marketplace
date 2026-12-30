---
name: security-audit
description: Use when auditing org repos or running images. Read-only.
version: 1.0.0
author: Niels Weistra (nielsweistra), Hermes Agent
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [Security, Audit, CVE, Secrets, Trivy, Gitleaks, Kubernetes, GitHub]
    related_skills: [helm-chart-authoring, github]
---

# Security Audit (repos and running images)

Org-wide audit of GitHub repos, and CVE scans of the container images actually in use.

## When to Use
- Auditing all or many repos of an org for secrets, vulnerable dependencies and settings
- Scanning the images running in a cluster or local Docker for CVEs

Don't use for: reviewing one PR (`github`) or designing auth flows (`advanced-secure-programming`).

## Rules
- Read-only: no PRs, settings or cluster changes unless asked afterwards.
- Never print or store a secret value (mask it) and never test a credential against a live system. Say that validity is unknown.
- A scan that failed is not clean: record errors per target and report what was not covered.
- Give a short prioritized report with one recommended first action.
- Delegate independent follow-ups (triage, reruns, upgrade planning) to subagents.
- Windows host: no Cygwin tooling; use Python, WSL or PowerShell, and give native programs `C:/...` paths.

## Repo audit
0. A request like "review all security" means the org the thread or project names: start the read-only audit and state that scope. First look for an earlier dated audit folder in the user's home. If one exists, run a delta: rescan only new repos and repos pushed since (copy its scan script), re-read the org settings, confirm the flagged files still exist, and label what was not re-run (e.g. images).
1. `gh repo list <org> --limit 500 --json name,isArchived,isFork,visibility,defaultBranchRef,pushedAt`.
2. Write a scan script to a file (inline heredocs can be blocked, always in unattended turns) that clones with full history and writes one JSON per repo, so a rerun resumes. Run it in the background with notify.
3. Per repo:
   - `gitleaks git --redact --report-format json`
   - `trivy fs --scanners vuln,misconfig --severity CRITICAL,HIGH --skip-db-update --cache-backend memory` (memory cache allows parallel runs; download the DB once first)
   - workflows: `actionlint`, `pull_request_target`, missing `permissions`, unpinned third-party actions, self-hosted runners on `pull_request`
   - `Dockerfile` base images
   - Helm: `dependency build`, `lint --strict`, `template` with an isolated `HELM_REPOSITORY_CONFIG`/`CACHE` (a stale global cache invalidates every result; see `helm-chart-authoring`)
4. Org and repo settings via `gh api`: 2FA requirement, default workflow token permission and PR approval, fork PR approval, runner groups, branch protection, secret scanning, Dependabot. An HTTP 403/404 means unavailable or disabled, not zero alerts. On GitHub Free only public repos can be protected.
5. Exclude forks from totals. Check `fork`/`parent` on new repos, since a fork floods the secret and dependency results with upstream noise.
- If `trivy fs` hits a Maven repository rate limit, rerun that repo with `--offline-scan` and report it as partial.
- A self-hosted-on-`pull_request` hit needs the `runs-on` expression and triggers read before it is reported; a guard can route fork PRs to hosted runners.

## Secret triage
- Order: public repos, private keys, cloud and trading/bookkeeping tokens, then the rest. Check HEAD and history; a removed secret is still leaked.
- Placeholders and built-in role IDs are common false positives. Count unreviewed test/docs/fork hits as unreviewed.
- For each real leak, search the same repo by file for companion credentials (token caches, `conf/*`, other scripts with the same key); pattern scanners miss saved access tokens.
- Fix is revoke or rotate first; deleting the file is not enough. For a public repo, also offer to make it private as immediate containment (needs the user's yes; it does not undo copies).

## Cluster secrets in logs
- Match the real Secret values in memory against every log line (plain, URL, JSON-escaped and all three base64 alignments); output only secret ns/name/key, log ns/app/container and counts.
- Split nested values (dockerconfigjson, gzip configs, Helm release payloads, private-key lines) and skip certificates and identifiers by key name.
- Triage hits before reporting: `existingSecret`, `*_file` paths, role and database names are identifiers stored under secret-looking keys, not leaks.
- Page Loki `query_range` backward by moving `end`, deduping the boundary timestamp. State the log retention window and which values were too short to search.

- Run a second pass with patterns (provider tokens, signed URLs, cookies, OAuth and login parameters, JSON-escaped key/values), because value matching misses user sessions and rotated secrets. Redact inside the script before anything is printed, and check the line count against `count_over_time`.
- Run the value and pattern passes as parallel subagents. Record findings on the ticket the user names without values or raw lines, including what was not covered; show personal-data examples shortened in the script.

## Running-image CVE scan
1. Inventory from the live cluster (`--context` explicit): pods including init containers, plus CronJob templates, plus `docker ps -a`. Scan the running digest from `imageID`.
2. `trivy image --scanners vuln --severity CRITICAL,HIGH --image-src remote`; record failures.
3. Private registry refusals: ask the user to `docker login`; do not read cluster pull secrets. `MANIFEST_UNKNOWN` for a running digest is a finding (a reschedule cannot pull it).
4. Report fixable criticals and end-of-life OS, ranked by exposure. Build the priority list from the whole table so no cluster image is skipped, and say that counts do not prove exploitability.

## Output
Keep scripts, raw JSON and the Markdown report in one dated folder under the user's home; open or attach the report.

## Findings on a kanban board
- One card per finding or incident, plus one for audit gaps; never secret values. Keep them blocked and assigned to the owner so no agent picks them up.
- Each card carries severity, confidence, state, `file:line` (or per-repo breakdown) and the containment step, so the owner can act without opening raw JSON.
- When another agent already created the cards, check them against the report and add missing detail as comments instead of duplicating cards.
