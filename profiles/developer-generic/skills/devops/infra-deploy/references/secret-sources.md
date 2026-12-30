# Secret sources: keyring, KeePass, pass

- `BW_ACCESS_TOKEN` is read from the environment, else the keyring (service name as set in the repo). `GH_PAT_CODESTYLE` also supports `make ... SECRET_SOURCE=keyring|keepass|pass` (`KEEPASS_DB`, `PASS_ENTRY`).
- `keyring` and `pykeepass` are not project dependencies: `poetry run python -m pip install keyring pykeepass`.
- Delete the `BW_ACCESS_TOKEN=` line from `.env.dev` to use another source; an empty value also overrides an exported token.
- WSL has no keyring backend and cannot read Windows Credential Manager. Install `gnome-keyring`, then `dbus-run-session -- bash` and unlock with `gnome-keyring-daemon --unlock --components=secrets`.
- Test with temporary `XDG_DATA_HOME` and `XDG_RUNTIME_DIR`, a throwaway kdbx or GPG home, so the user's own stores stay untouched.
- Real master or sudo passwords: send the script to the user's tmux session, let them type there, read with `capture-pane`.
- Under the Makefile's `bash -eu`, expand optional secrets as `${VAR:+...}`, because an unset variable aborts the recipe.
