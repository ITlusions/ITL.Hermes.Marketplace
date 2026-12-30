---
name: hermes-install-maintenance
description: "Use when checking Hermes API keys, billing or updates."
---

# Hermes install maintenance

Class: verifying which credential Hermes uses, how it is billed, and updating a
local install. The bundled `hermes-agent` skill covers general usage.

## Verify a key ("does it work?")

Test with real requests, not only `hermes status`:

1. One-shot chat: `hermes chat -q "Reply with the single word OK."`
2. Direct POST to /v1/messages with the key read from `.env` inside Python.
   Print only the HTTP status, the `anthropic-organization-id` header, and the
   key family prefix. Never print the key.
3. Check how Hermes classifies it: `_is_oauth_token(key)` (grep for it under
   `agent/`; the module moves between versions).

A 200 does not show which balance pays. Say so.

## Billing: key classification

- Seen Dec 2026: an older build treated `sk-ant-svc*` (service account keys) as
  subscription OAuth, sending Bearer auth with a `claude-code/` user agent.
  Newer upstream code lists sk-ant-api/usr/svc/admin as normal API keys.
- Before blaming the key, compare with upstream without updating:
  `git fetch -q; git grep -n -A10 "def _is_oauth_token" @{u} -- agent`
- That misclassification causing the wrong balance to be charged is an
  inference, not verified. Only the Console billing page can confirm it.
- Read `references/anthropic-api-credits.md` for what monthly plan credits cover.

## Updating from inside a session (Windows)

- `hermes update` restarts processes and replaces the venv that runs the chat.
  `hermes update --help` lists the guards; avoid `--force-venv`.
- Check first: local commits and modified files (`git status -sb`). The updater
  can reset a diverged checkout to origin; tell the user.
- Holders to close: CLI chats, the desktop app (including tray), gateway.
- Possible approach, NOT yet verified end to end: a detached PowerShell script
  (started via `Invoke-CimMethod Win32_Process Create`) that waits for those
  processes to exit, runs `hermes update --yes --backup`, and logs the result to
  `%LOCALAPPDATA%\hermes\logs\`. Only the launch and waiting were observed.
  Report it as pending, never as updated, until the log shows the exit code.
