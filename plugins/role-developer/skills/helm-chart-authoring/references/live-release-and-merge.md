# Changing a live release, then merging and cleaning up

## Before upgrading a shared release (e.g. itl-keycloak)
- Before installing "the chart", diff its latest release tag and `main` against `develop`: a merged feature or fix can be missing from the published version, because publishing happens only from `main`. State which ref you install from.
- First check that the release is used at all: Gateway/Ingress status, attached routes, access logs. Ops docs can describe certificates or issuers that were never built; verify them in the cluster.
- Render the repo chart with its overlay and compare the object set with `helm get manifest`: an upgrade can add workloads that the base values enable and delete Secrets that were declared inline at install time.
- `helm get values` prints inline passwords in plaintext. Parse it in a script and mask values instead of dumping it.
- Compare with live first: `helm get values` to a file, `helm upgrade --dry-run=server` with it, diff the manifests per object (image digests included; resolve them to versions with `docker buildx imagetools inspect`).
- Hook resources are not in `helm get manifest`, and a hook ConfigMap in the cluster can be stale. To claim what is or is not live in a Keycloak realm, query the realm itself (Admin API, or a read-only psql session on the CNPG primary). Inferring from the ConfigMap gave a wrong "Argo CD roles are not live" claim.
- keycloak-config-cli lists can be authoritative (groups were once deleted). Check the IMPORT_MANAGED_* settings.

## Upgrading a Keycloak release that applies a realm file
1. Check the live value of `keycloakConfig.enabled`: when false, a plain upgrade changes no realm config, so the change list and the command must say whether it is switched on.
2. Replay locally: load a masked export of the live realm into a local Keycloak (target version), run the job's config-cli image with the job's env and the branch's realm file, and diff realm and example tokens before and after. An empty-realm import misses what an import takes away.
3. Look for these losses: a `${VAR}` secret stored literally (use `$(env:VAR)`, `IMPORT_VARSUBSTITUTION_ENABLED=true` and the env from a Secret); role mappings removed (`IMPORT_MANAGED_CLIENT_SCOPE_MAPPING` and `IMPORT_MANAGED_SCOPE_MAPPING=no-delete`); `sub` and roles gone from tokens because a client's `defaultClientScopes` replaces the whole list (include `basic`, `acr`, `roles`, `web-origins`).
4. Report the change list (breaks, fixes, restarts and image bumps, untested parts) and get approval; rerun the replay on the fixed branch and compare with the approved list.
5. Make a fresh database dump first (`kubectl create job <name> --from=cronjob/<release>-pg-dump`), save the manifest, then `helm upgrade --reset-values` with freshly read live values, after a `--dry-run=server` diff. Expect a rolling restart.
6. Afterwards: rollout status, the login page per client (`/auth` with its redirect URI), and each confidential client's secret by a `client_credentials` request next to a wrong-secret control: "not enabled to retrieve service account" means the secret is right, "Invalid client credentials" means it is not. Ask the user to test a real login.

## Realm roles and admin access
- Realm roles belong in the chart's `files/realm-config/*.yaml` under `roles.realm`. Membership is assigned by hand. A merge does not create the role until the release is upgraded, so say that plainly.
- Do not enable a disabled admin account or hunt for other credentials without the user's say-so.

## Merging and branch cleanup (ITL.Helm.Charts)
- A branch behind `develop` can show security-scan failures for charts it never touched. Merge `origin/develop` into it, check `git diff --name-only origin/develop...HEAD`, then re-run checks.
- After squash merges `ahead=N` stays nonzero. A branch is safe to delete when `git merge-tree --write-tree origin/develop <branch>` equals `origin/develop^{tree}`.
- Keep branches with own changes, unpushed commits or dirty worktrees, and report them.
- On Windows, `cd` out of a worktree before `git worktree remove`, or the folder is left behind.
