# Adding a Keycloak client, role or group for an application

Read ITL.K8s `docs/3-authentication/` before proposing any name: 3.10 (checklist), 3.5 (naming), 3.4 (personas), 3.8 (claims). They are documented rules; say if the live realm was not checked against them.

## Naming
- Client: `<resource>[-<action>]`.
- Permission (realm role): `<resource>.<action>`.
- Group: the role name as a path (`/<resource>/<action>`). Roles go onto groups, never onto users. Membership stays manual.
- Do not add a personal permission to a shared persona composite such as `platform.admin`.
- The role format still has open variants across charts; name the one you followed.

## Where the client is defined
- `charts/itlusions-keycloak/files/realm-config/` when it needs PKCE, a public client, attributes, or a login restriction. The `KeycloakOIDCClient` CRD has no attributes or PKCE field and creates no protocol mappers.
- Public login client: standard flow only, service accounts and direct grants off, full scope off, PKCE S256, exact redirect URI, a `resource-id` UUID that also goes into the SDK resource registry.

## Adding to the realm config file
- App login with client roles: client, `roles.client.<app>`, composite realm roles, a `<app>-roles` client scope writing `<app>_roles` (ID token and userinfo), and groups carrying `realmRoles`.
- Omit `secret:` for a confidential client so Keycloak generates it, and have the app read it from a Secret. A `${VAR}` secret only works if the config job sets the variable and enables variable substitution; otherwise the literal text can become the secret. Check the job for both.
- Check the config job's `IMPORT_MANAGED_*` settings and set `no-delete` for every object type that other charts or people also manage, so an import cannot remove them.
- Instance hostnames go into the app's `values-<instance>.yaml`; the chart defaults stay generic.

## Proving login locally (no cluster)
Run Keycloak (live version, `start-dev`, `--hostname=http://localhost:<port> --hostname-backchannel-dynamic=true`), import only the app's objects from the repo's realm file with the job's keycloak-config-cli image, then run the app image with the settings read from the values file. Script the authorization-code flow once per role plus one user without a role, and assert the app-side role and the denial. With Python `urllib`, set `cookie.secure = False` after loading the login page, or Keycloak answers 400 on the credential POST. On Windows, force IPv4 (wrap `socket.getaddrinfo`) for `localhost`, because Docker Desktop's `::1` forward can hang the script while `curl` still works.

If a setup Job calls the admin API with a service account, create the test account exactly as the chart's bootstrap job does (server features, default client scopes such as `kc-admin-api`, role and scope mappings). A shortcut account with the master `admin` role can get 401 and looks like a Job bug.

## SpotINFO repos (a different pattern; no ITL names, realms or hostnames)
- `spotinfo-keycloak` `realmConfig.platformRoles.scopes` creates client scopes that put the realm roles `spotinfo-<env>-platform-{admin,developer,viewer}` into a claim. Reuse these roles; add a scope, not new groups.
- The app chart creates a `KeycloakOIDCClient`, the client Secret in both namespaces (reused through `lookup`) and a hook Job that attaches `profile`, `email` and the roles scope, turns full scope off and sets PKCE. `spotinfo-headlamp` is the model. All of it is opt-in with empty required values.
- The infra repo has its own `spotinfo-keycloak` chart and configures the realm from `src/provisioning/keycloak.py`. Check which one runs the environment, and say that a scope added only in the chart repo may not reach it.

## Restricting who may log in
- Applications should check the permission from a claim. If the app cannot, enforce the role in a login flow bound to that client only, and record it as an exception in 3.8.
- For a single-owner or privileged app: require MFA (passkey), short sessions, and no public exposure.
- Test with a user with the role and one without, including an existing SSO session and removal from the group.

## Also required
Update the tables in 3.4 and 3.5, get a second reviewer, and compare the target branch with live before upgrading Keycloak.
