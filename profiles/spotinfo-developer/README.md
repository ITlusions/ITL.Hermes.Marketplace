# spotinfo-developer profile

Hermes profile for SPOTinfo work: persona with the team conventions, settings and 16 skills.
It contains SPOTinfo internals, so keep it inside this private repository.

## Install

    git clone https://github.com/ITlusions/ITL.Hermes.Marketplace
    hermes profile install ./ITL.Hermes.Marketplace/profiles/spotinfo-developer --alias

If you already have a profile with this name, try it under another one first: add `--name spotinfo-test`.

The persona expects local clones under `D:\repos\SpotINFO`. Change `SOUL.md` if yours live elsewhere.

## Plugins

Plugins are not bundled. Install and enable them:

    hermes -p spotinfo-developer plugins install claude-subscription-directsdk
    hermes -p spotinfo-developer plugins install github-copilot
    hermes -p spotinfo-developer plugins enable security-guidance

For Copilot, sign in once per profile with your own GitHub account:

    hermes -p spotinfo-developer auth add copilot

## Not included

Credentials, memories, sessions, cron jobs, command allowlists and local model providers.
