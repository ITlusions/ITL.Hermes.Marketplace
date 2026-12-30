# Changing a live release, then merging and cleaning up

## Before upgrading a shared release (e.g. itl-keycloak)
- First check that the release is used at all: Gateway/Ingress status, attached routes, access logs. Ops docs can describe certificates or issuers that were never built; verify them in the cluster.
- Render the repo chart with its overlay and compare the object set with `helm get manifest`: an upgrade can add workloads that the base values enable and delete Secrets that were declared inline at install time.
- `helm get values` prints inline passwords in plaintext. Parse it in a script and mask values instead of dumping it.
- Compare with live first: `helm get values` to a file, `helm upgrade --dry-run=server` with it, diff the manifests per object (image digests included; resolve them to versions with `docker buildx imagetools inspect`).
- Hook resources are not in `helm get manifest`, and a hook ConfigMap in the cluster can be stale. To claim what is or is not live in a Keycloak realm, query the realm itself (Admin API, or a read-only psql session on the CNPG primary). Inferring from the ConfigMap gave a wrong "Argo CD roles are not live" claim.
- keycloak-config-cli lists can be authoritative (groups were once deleted). Check the IMPORT_MANAGED_* settings.

## Realm roles and admin access
- Realm roles belong in the chart's `files/realm-config/*.yaml` under `roles.realm`. Membership is assigned by hand. A merge does not create the role until the release is upgraded, so say that plainly.
- Do not enable a disabled admin account or hunt for other credentials without the user's say-so.

## Merging and branch cleanup (ITL.Helm.Charts)
- A branch behind `develop` can show security-scan failures for charts it never touched. Merge `origin/develop` into it, check `git diff --name-only origin/develop...HEAD`, then re-run checks.
- After squash merges `ahead=N` stays nonzero. A branch is safe to delete when `git merge-tree --write-tree origin/develop <branch>` equals `origin/develop^{tree}`.
- Keep branches with own changes, unpushed commits or dirty worktrees, and report them.
- On Windows, `cd` out of a worktree before `git worktree remove`, or the folder is left behind.
