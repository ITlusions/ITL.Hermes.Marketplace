---
name: tmux-agent-dashboards
description: Use when changing the tmux windows that follow agents.
version: 1.0.0
metadata:
  hermes:
    tags: [tmux, wsl, hermes, monitoring, itl]
---

# tmux dashboards for agent sessions

The windows come from the `ITL.TMux` repo (`D:/repos/ITL.TMux`, `profiles/<window>/setup.sh`; `profiles/session/setup.sh` rebuilds all). tmux runs in WSL, Hermes on Windows.

## What the user wants shown

- One window per Hermes profile (`hermes-<profile>`), with a pane per active session, detected automatically.
- Complete output: no default truncation and no profile left out, because a follower fixed on one profile reads as missing data.
- A scrollable list of all sessions that opens one on a single click, laid out as a table with a header row: status, task status, created, latest activity, profile, message count, title; newest activity first.

## Layout of the pieces

- `profiles/hermes/follow.py`: read-only follower; `<profile> [session-id]`, and `<profile> --list <minutes>` for active sessions.
- `profiles/hermes/panes.sh`: watcher that opens and closes panes; started by `setup.sh` through `tmux run-shell -b`, so it outlives the starting shell. `ACTIVE_MINUTES` and `MAX_PANES` tune it.
- `profiles/hermes/sessions.sh`: the `hermes-sessions` window, an fzf table of all sessions (rows from `follow.py all --sessions`, header via `--header-lines=1`, `left-click` and `enter` bound to open); a click or Enter opens one in an `s-<id>` window, or jumps to it when already open. Test clicks by sending SGR mouse sequences with `tmux send-keys -l`.
- Session data: `%LOCALAPPDATA%/hermes/state.db` (profile `default`) and `hermes/profiles/<name>/state.db`. Kanban titles: `hermes/kanban.db` plus `hermes/kanban/boards/*/kanban.db`.
- `~/hermes-follow.py` and `.sh` in the Windows home are a hand-made copy of the follower; check which one a running pane executes before editing.

## Procedure

1. Inspect what runs now: `tmux list-windows -a -F '#{session_name}:#{window_index} #{window_name} | #{pane_start_command}'`, then `capture-pane` on the window in question.
2. Edit in the repo on a branch.
3. Rebuild with `wsl.exe -e bash -lc 'bash .../profiles/hermes/setup.sh <session>'`.
4. Verify from a new `wsl.exe` call: panes per window with their titles, one watcher in `ps`, and a short `ACTIVE_MINUTES` run to see idle panes close.

## Pitfalls

- Read SQLite databases with the Windows Python, not WSL Python on `/mnt/c`, because locking across that boundary is unreliable with a live writer.
- Verify output in newly created windows: `respawn-window` keeps the old scrollback, so counts include what the previous program printed.
- Strip `#` from anything used as a pane title, because tmux expands it, including `#(command)`, and session titles are model-written.
- A Windows program overwrites the pane title with its path; print the title escape from the program itself.
- A failed session listing must leave panes as they are, so a locked database does not close them all.
- `history-limit` caps each pane's scrollback; say so when a long history is shown.
- The user may be attached while you test, so close only windows you know your test opened, and say which may be left over.
