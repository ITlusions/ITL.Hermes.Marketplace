# Reviewing an existing chart

A review reports; it changes nothing in the repo, PRs or clusters.

## Order
1. Fetch, then export the target ref with `git archive origin/<branch>` into scratch. The clone may sit on a stale branch with local work.
2. `helm dependency build` with an isolated `HELM_REPOSITORY_CONFIG`/`CACHE`, then `lint --strict` and `template` for the defaults and every example, keeping the renders. An example that fails on a `<placeholder>` is by design; read the error before calling it a defect.
3. Delegate three parallel read-only reviewers, each given the snapshot and render paths: security; template and runtime correctness; docs, CI, publishing and consumption by the deploy repo.
4. Merge into one ranked list: a few "fix first" items, the rest in a table, then what was not tested. Mark inferred effects as inferred.

## Checks that find real defects
- Run the rendered log and trace masking in the pinned collector with fake values (API key auth schemes, cloud secret keys, cookies, URL passwords, signed URLs, escaped JSON). Reading the regex does not show what leaks.
- `lookup` with a `randAlphaNum` fallback: render twice and diff. GitOps renders without a cluster, so the secret rotates on every sync.
- Run hook scripts with stubbed `curl`/`kubectl`: a failed cleanup must exit non-zero, and a retry after a half-finished attempt must still do the remaining work.
- Turn each feature switch off and check that objects a hook created do not stay in effect.
- Render long release and namespace names; truncation after a suffix collides cluster-scoped names.
- Check which profiles CI renders and scans; components that are off by default are otherwise unchecked.
- In the deploy repo, check the chart version constraint; a wide range auto-deploys breaking 0.x releases.
