# Provisioning cloud resources from a chart (Helm hook Job)

The user wants this Helm-native, inside the chart that needs the resource: no external provisioning script.

## Shape
- Opt-in (`<feature>.provision.enabled: false`). Required values stay empty and use `required`. The API token comes from an existing Secret.
- `pre-install,pre-upgrade` hooks: ServiceAccount, Role and RoleBinding at weight -10, Job at -5, delete policy `before-hook-creation,hook-succeeded`.
- Idempotent: exit early when the output Secret exists (`kubectl get --ignore-not-found`), so upgrades make no API calls.
- RBAC: `get` on that Secret by `resourceNames`, plus `create` (it cannot be limited by name).
- Temporary high-privilege credentials are removed in an `EXIT` trap; also remove a newly made key if writing the Secret fails.
- Keep tokens off argv (`curl -H @file`, `-K file`); build JSON with `jq`.
- Non-root, read-only root filesystem with a `/tmp` emptyDir, resource limits. `alpine/k8s` has curl, jq and kubectl.
- `sh` as PID 1 ignores SIGTERM unless trapped: trap TERM and INT besides `EXIT`, give every curl and kubectl call a time limit (a trap waits for the foreground command), and ignore the signals around "store the credential and mark it in use" so cleanup cannot delete a stored key.
- A failed delete of a temporary credential must fail the Job and keep the token; the retry Pod's early exit must first delete the leftover by name, or it turns the failure green.
- Test this by running the rendered script in the Job image as PID 1 with a mock API and a `kubectl` stand-in (`docker kill -s TERM`); no cluster needed.
- Never delete on uninstall. Hook-created objects are not release-owned; document what survives uninstall and namespace deletion.

## Key rotation
Provisioning a credential is not enough: the user expects it to be saved and checked for rotation.
- Daily CronJob sharing one script (named template, `MODE` env) with the hook Job; `afterDays: 0` disables it. Its ServiceAccount and Role are normal release objects, limited by `resourceNames` to the Secret and the workload.
- Act only on Secrets the chart created (creation-time annotation). Rotate when the key is too old or rejected (403); any other check result fails the Job without rotating, so an outage does not churn keys.
- Order: create, test the new key, patch the Secret (recording the old key id), `rollout restart` and wait (env vars do not reload), then delete the old key. A run that finds a recorded old key finishes that first, so a crash never strands it.
- Test with a mock that creates and removes real MinIO users (`MinioAdmin(endpoint=...)`), so a removed key really fails: young key, aged annotation, revoked key, then query data written before.
- State that the API token is now used permanently, and that GitOps may revert the restart annotation (check on the first run).

## One set of values for every environment
- Argo CD renders with `helm template`, so `lookup` returns nothing: read cluster facts (e.g. an `environment` node label) in the Job at runtime, not in templates.
- Append the label value to the bucket name; fail when no node has it or nodes disagree. Grant `list` on nodes through a hook-scoped ClusterRole.
- The rotation run must take the bucket from the generated Secret (`S3_BUCKET`), not from the values, or it checks and grants the unsuffixed name.
- A name built from the environment alone is shared by every cluster of that environment and they corrupt each other's index; include a cluster identifier when several can exist, or say so.
- Confirm who sets the label before relying on it. In a deploy repo that manages node pools, add it there (small change, survives pool replacement); a hand-set label is lost when a pool is replaced. A DigitalOcean pool update body needs the current `count`, and a new pool attribute updates every existing cluster on its next provisioning run.

## App settings chosen from cluster facts
When a subchart setting must follow a node label, templates cannot compute it (no `lookup` under Argo CD):
- A hook Job reads the label, picks from a per-environment map in the values (with a `default`), and writes a ConfigMap.
- The app reads it through `envFrom` (`optional: true`) and env expansion with a fallback (Loki: `-config.expand-env=true` and `${NAME:-default}`). Update example overlays that reset `extraArgs` or `extraEnvFrom`, or they drop the mechanism.
- Restart the workload before or with the write only when the value changes; env vars do not reload. An unchanged upgrade must not restart.
- Prove it on kind: install, relabel, upgrade, upgrade again, reading the running config each time.

## DigitalOcean Spaces
- The DigitalOcean API creates access keys (`POST /v2/spaces/keys`, `DELETE /v2/spaces/keys/<access_key>`), not buckets. Create a temporary `fullaccess` key, `PUT` the bucket with `curl --aws-sigv4 "aws:amz:us-east-1:s3"` (retry while the key propagates), then create a `readwrite` key scoped to the bucket.
- `BucketAlreadyOwnedByYou` is success; `BucketAlreadyExists` means the name is taken.
- Spaces limits requests per second per bucket, not IOPS, and its limits page lists known S3 gaps (e.g. `ListObjectsV2` pagination). Read it before putting an app with large listings on Spaces; a MinIO test will not show these.
- No bucket deletion protection is documented: only empty buckets can be deleted and a destroyed one is recoverable for a week. Versioning is API-only and works against log retention.

## API token custody
State these before recommending where the token lives:
- A token that may create Spaces keys can create a full-access one for the whole team, so a bucket-scoped app key does not protect other buckets from whoever reads the token. A separate team isolates it; within one team, use a dedicated expiring token.
- Do not reuse a deployment PAT in the cluster; it is usually far broader.
- Make the token `secretKeyRef` `optional: true` and fail in the script only when a key must be created or rotated; otherwise every upgrade depends on the Secret even when the Job exits early.
- Offer opt-in `removeTokenSecret`: after the work succeeds (and after temporary keys are deleted) the Job deletes the token Secret, with `delete` RBAC limited by `resourceNames`. Deletion does not revoke the token, so require a short expiry. Rotation then fails with a clear message until the Secret is recreated. Test: install removes it, upgrade and check pass without it, due rotation fails unchanged, recreated Secret rotates and is removed again.
- DigitalOcean has no service accounts or team-owned tokens: each PAT belongs to a person. Use a bot user with a shared mailbox, 2FA, custom scopes (`spaces_key:create_credentials`, `spaces_key:delete`) and an expiry. An OAuth app is still user-bound and adds refresh-token storage.
- DigitalOcean team SSO works with Keycloak over OIDC (redirect `https://cloud.digitalocean.com/sessions/sso/callback`) for panel logins only; Spaces API access stays key-based.
- A browser setup page with OAuth login is more attack surface than a token Secret for a single-account chart; advise against it.

## Proving it without a cloud account
Make the API URL and S3 endpoint values. Run kind-on-Windows pitfalls in mind: give `--kubeconfig` as a `C:/...` path (a git-bash `$PWD` path lands in `C:\c\...` and later `kubectl` falls back to localhost); if `kind load` fails with `unknown containerd config version`, use `docker save --platform linux/amd64 <img> | docker exec -i <node> ctr -n k8s.io images import -`. A failing hook Job makes Helm 4 wait the whole `--timeout`, so keep one failing upgrade per tool call, or the call is killed and the release stays `pending-upgrade`. On kind, run a small HTTP mock of the key endpoints plus MinIO with an empty data directory. Test: wrong token fails and leaves no Secret; good token creates bucket and Secret and the app works; upgrade makes no new calls; hook resources are gone. Say that the real API, token scopes and Argo CD hook handling are untested.
