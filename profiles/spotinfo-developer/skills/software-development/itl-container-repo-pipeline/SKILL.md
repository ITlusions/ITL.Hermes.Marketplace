---
name: itl-container-repo-pipeline
description: Use when adding CI/publishing to an ITL Docker repo.
---

# ITL container image repo: CI, release and publish

The user expects the same reusable workflows, GitFlow, release and publishing as the other ITL repos. Copy an existing caller, do not design a new one: `ITL.Forgejo/.github/workflows/build-and-push-portal.yaml`. Guide: `ITL.Github/docs/guides/docker-service.md`.

## Steps
1. Layout: `src/`, `tests/`, `Dockerfile`, `requirements.txt`, `requirements-dev.txt` at the root. `ARG BASE_VERSION=X.Y.Z` in the Dockerfile is the version floor.
2. Create `develop`; work on `feature/**` and open the PR to `develop`.
3. Call `_managed-detect-version`, `_managed-ci-docker`, `_managed-auto-tag`, `_managed-docker-retag`, `_managed-release-gh` from ITlusions/ITL.Github, pinned to its latest `vX.Y.Z` release.
4. Caller permissions: `actions: read`, `contents: write`, `id-token: write`.
5. Behaviour: feature and PR build without push; `develop` pushes a dev tag; `main` pushes, tags `vX.Y.Z`, retags and releases. Ask before promoting to `main`, since that releases.

## Registry access (OIDC, no stored secret)
- A `CIIntegration` (namespace `forgejo`, itl cluster) sets the repo variables `FORGEJO_OIDC_AUDIENCE` and `FORGEJO_OIDC_READ_AUDIENCE`.
- After a repo rename, check `spec.repoName`: the claim rule `repository=<org>/<repo>` must match the new name exactly. The reconciler runs every 5 minutes.

## Verification
Do not rely on the CI log alone. Pull the image and import the app. If the local docker login is rejected, run a short-lived pod in `forgejo` using the `forgejo-image-pull` secret, compare the digest with the pushed one, then delete the pod.
