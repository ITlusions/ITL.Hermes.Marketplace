# Running a deploy target from WSL

## Preflight, before launching
1. Git auth: check `git config --show-origin --get-regexp '^credential'` and prove it with `GIT_TERMINAL_PROMPT=0 git ls-remote <url>`, because a helper path pointing at a missing Windows Git install drops into a username prompt mid-run. With `gh` logged in inside WSL, `gh auth setup-git` fixes github.com; a Windows Git Credential Manager helper path must match the real install drive.
2. Cloud state: list existing clusters and databases, and compare them with the cluster name in the env file. Ask whether to update the existing cluster, create another (billed) or rebuild (destroys data). Leave clusters owned by colleagues alone.
3. Revision: ask which branch to deploy when GitOps will track it, merge the base branch in and push first.
4. Tooling and tokens: check the tools and token variables the target needs in the interactive shell that will run it.

## Run
- Clone into the WSL filesystem, not `/mnt/c` or `/mnt/d`, to avoid clock skew warnings. Use a real branch checkout; a detached HEAD can abort scripts that derive a revision from it.
- Copy the env file with `install -m 600` and strip CR line endings.
- Start the script in the user's tmux session with `tee` to a log, so they can answer prompts.
- Get one completion notification from a background `tail --pid=<script pid> -f /dev/null` followed by a grep of the log.
- Capture the pane shortly after start; an auth or password prompt looks like a silent hang.
- For multi-step commands, write a script file and run `wsl.exe -e bash <script>`; a `pkill -f <pattern>` inside `bash -c '...'` matches its own command line and kills the whole run before anything executes.
