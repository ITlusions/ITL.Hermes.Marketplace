# Testing keyring, KeePass and pass secret sources

## Secrets handling
- Never print a secret or take a master password in chat. Report presence, counts and exit codes only.
- Copy a token between stores (env file to keyring) only when the user chooses that. Tell them an env file still defining the variable takes precedence over the keyring.
- Test KeePass with a throwaway `.kdbx` holding a dummy entry, then delete it. The user's real database needs them to type the password themselves.

## Setup
- Build a venv outside the worktree with the project's Python (`uv venv -p <ver> <path>`, then `VIRTUAL_ENV=<path> poetry install --no-root`) and call its `python.exe` by full path, because a bare `python` under Hermes resolves to the Hermes venv.
- Add `keyring` and `pykeepass` with `uv pip install` if the project leaves them out of its dependencies.
- For a subset of tests, pass `--no-cov` so a repo-wide coverage gate does not fail the run, and `--noconftest` if conftest needs a live cluster.

## Keyring in WSL or headless Linux
- Unlock inside `dbus-run-session -- bash` with `printf '%s' "$pw" | gnome-keyring-daemon --unlock --components=secrets`; with the same data directory the stored entries persist across sessions.
- Install `keyring` into the environment `make` uses (`poetry run python -m pip install`).
- Treat any backend exception as "no token", not only `ImportError`, because a missing backend raises `NoKeyringError`.

## Exercising Make targets
- Native Windows may lack `make`; run it in WSL with a `poetry` shim on PATH that execs the venv python. WSL cannot read Windows Credential Manager, so test the keyring source from native Python and KeePass through WSL.
- A Makefile that includes `.env.<env>` needs one in the worktree; copy the sample.
- Drive a `getpass` prompt with Python `pty.fork`.
- Run the real target with stubbed `which`, `curl`, `tar` and `poetry` on PATH to cover success and missing-secret paths without downloads.

## Pitfall
- Under `.SHELLFLAGS := -eu`, a recipe that warns and continues without a token still aborts on a later bare `$${TOKEN}`. Use `$${TOKEN:+-H "Authorization: token $$TOKEN"}` so the header is passed only when set.
