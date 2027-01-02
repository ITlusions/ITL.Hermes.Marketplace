---
name: braincell-cache
description: "Find and save NexusTrade analyses in the BrainCell cache. Use before analysing a ticker and after finishing one."
---

# BrainCell cache

The BrainCell cache is the agent's git-based memory storage: a Git repository of notes that you clone to `~/.itl/braincell-cache`, or point `BRAINCELL_CACHE` at.
Notes sit in its root as `bc-*.json`, indexed in `_index.json`.

## Before an analysis

```
python ${HERMES_SKILL_DIR}/scripts/notes.py find TICKER
```

Read the newest relevant notes with `read_file`. Treat them as dated records: prices and levels in them may be stale.

## After an analysis

Write the full text to a temporary file, then:

```
python ${HERMES_SKILL_DIR}/scripts/notes.py save --ticker TICKER --content-file FILE [--kind analysis|risk-review|portfolio|journal]
```

It writes the note in the cache's format and rebuilds the index. Say which file was saved.

## Git

Never commit or push in that repository unless asked. It holds other uncommitted work, so when asked to commit,
add only the files you name.
