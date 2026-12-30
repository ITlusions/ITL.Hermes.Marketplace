# Rolling a chart with a Keycloak-protected page onto the live cluster

## Keycloak role gate
- A KeycloakOIDCClient gets "Full scope allowed" OFF. Assigning the realm role to the user is not enough: also add the role on Clients > <client> > Client scopes > <client>-dedicated > Scope. Otherwise the app answers 403. The CR does not set this, so record it in the chart/realm config or it is lost on recreate.
- To define a realm role in code: `roles.realm` in `charts/itlusions-keycloak/files/realm-config/itlusions-shared.yaml`. Membership stays manual.
- Do not assume the pod's bootstrap admin (`temp-admin`) or the breakglass secret works (breakglass was "Account disabled"). Do not enable accounts to get in.

## Before a helm upgrade of a shared service
The user asks to compare with live first. Compare:
1. `helm upgrade --dry-run=server` with `helm get values`, diffed per object against `helm get manifest` (this showed an unannounced Keycloak image bump via the operator env).
2. Realm file vs. database (read-only psql on the CNPG primary with `default_transaction_read_only=on`). A live ConfigMap from the last hook run can be stale while the realm already has the objects, so trust the database.

## Changing the console through the user's browser
The Hermes browser is a separate, logged-out session. When the user is signed in in their own browser with the Claude extension (worked in Brave), delegate a narrowly scoped task:
`claude --chrome -p --allowedTools "mcp__claude-in-chrome" --disallowedTools "Bash,Edit,Write,mcp__claude-in-chrome__javascript_tool" --max-turns 40 < task.txt`
The task file states the exact change, "change nothing else", and "stop at a login screen". Verify the result independently afterwards. Ask before using it.

## Shell notes (Windows host)
- Long inline heredocs can be hard-blocked by the command parser: write a script file and run it.
- A new worktree needs `helm dependency build` (empty `HELM_REPOSITORY_CONFIG`) before `helm lint`.
- `git worktree remove` fails while the shell's cwd is inside it; `cd` out first.

## Merging and branch cleanup
- A PR that fails security scans on charts it did not touch is usually behind the base branch: merge the base in and rerun.
- Delete a squash-merged branch only when `git merge-tree --write-tree origin/develop <branch>` equals `origin/develop^{tree}`.
