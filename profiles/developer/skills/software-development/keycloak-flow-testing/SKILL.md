---
name: keycloak-flow-testing
description: Use when changing Keycloak auth flows. Prove them locally.
---
# Testing Keycloak authentication flows

## Setup
- Run Keycloak (start-dev) and keycloak-config-cli on one docker network, with the exact env and image tag the deploy job uses. Check the chart's default tag too; it can differ from what the docs say.
- Drive logins with Playwright Chromium plus a CDP virtual authenticator, in a scratch venv. Browse to `localhost`, not an IP: WebAuthn needs a host name.
- Map real redirect hosts to `~NOTFOUND` (`--host-resolver-rules`) and record the callback from `page.on('request')`; `route()` does not catch 302 targets.
- A second realm serves as identity provider. Do not name its client `broker`: that is a built-in bearer-only client and the create returns 409.
- keycloak.v2 'Try Another Way' entries are `.select-auth-box-parent`.

## Optional second factor, mandatory MFA
- Alternatives with nothing configured fail the login; they do not enrol.
- Use a CONDITIONAL subflow (`conditional-user-configured` + ALTERNATIVE factors), then a CONDITIONAL enrol subflow (`conditional-sub-flow-executed` = not-executed + REQUIRED OTP).
- Never list enrolment as an alternative: a password-only user could add a factor. Prove it by posting a hand-picked `authenticationExecution`.

## Upgrade
- Import the old realm file, then the new one; compare executions, configs, client override and IdP post login flow with a fresh install.
- Enable admin events: config-cli recreates changed flows, binds clients to a temporary empty flow (fails closed) and clears IdP post login flows meanwhile (fails open). State this in the PR.

## Passkey sign-in problems on a live realm
- Read the facts first: the user's `webauthn` rows in `credential` (label, aaguid, transports, created) and the login error events. `NotAllowedError` only says the browser step was cancelled or found nothing.
- Windows Hello keeps one passkey per site and user, so registering a second one on the same PC overwrites the first. Never advise deleting a "test" credential before checking which key the device still holds (`certutil -csp "Microsoft Passport Key Storage Provider" -key`, match the SHA-256 of the RP ID). A Windows prompt offering only phone or security key means this PC has no matching key.
- A passkey that works in the phone browser but not inside an app points at the app's embedded sign-in view, not the realm. Offer the authenticator code there.
- Keep a code (OTP) alternative available, so a lost or unreachable passkey never locks the user out.

## Live rollout
- Load the `helm-chart-authoring` skill and read its live-release reference (block the app while flows are recreated, ship only approved commits) and its Keycloak client onboarding reference (enrolment links, login theme).
