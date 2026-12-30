---
name: secret-scan-triage
description: Use when triaging gitleaks hits. Classify without leaking.
---

# Secret-scan triage

1. Stored reports often drop the matched value. Rerun `gitleaks git <clone> --report-format json --report-path - --log-level error` and keep stdout in a Python variable, so values never reach disk or the console.
2. Group hits by (repo, value) and compare values across repos; one decision then covers all locations, and reuse in a public repo stands out.
3. Print only shape (length, charset, entropy, has `...`/`your`/`demo`) and masked context lines. Mask anything assigned to password/secret/token names, not just long strings.
4. gitleaks decodes base64: one Kubernetes Secret can yield several hits for the same value.
5. Upstream provenance: check each flagged commit exists upstream without logging in (Forgejo: `codeberg.org/api/v1/repos/forgejo/forgejo/git/commits/<sha>`; GitHub: `github.com/<upstream>/branch_commits/<sha>`, empty when only in a fork). Confirm an own-org commit returns 404 as a control.
6. Vendored charts/docs: fetch the upstream file and test membership of the value in memory, printing only the boolean.
7. Before writing the report, assert that no matched value occurs in its text.
