# developer-generic profile

Generic developer profile for Hermes: persona with team conventions, settings and 16 skills.
It contains internal conventions, so keep it inside this private repository.

## Install

    git clone https://github.com/ITlusions/ITL.Hermes.Marketplace
    hermes profile install ./ITL.Hermes.Marketplace/profiles/developer-generic --alias

If you already have a profile with this name, try it under another one first: add `--name developer-test`.

The persona expects local clones under `D:\repos`. Change `SOUL.md` if yours live elsewhere.

## Plugins

Plugins are not bundled. Install and enable them:

    hermes -p developer-generic plugins install claude-subscription-directsdk
    hermes -p developer-generic plugins install github-copilot
    hermes -p developer-generic plugins enable security-guidance

For Copilot, sign in once per profile with your own GitHub account:

    hermes -p developer-generic auth add copilot

## Not included

Credentials, memories, sessions, cron jobs, command allowlists and local model providers.
