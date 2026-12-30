# developer profile

Hermes profile for software development: persona, settings and 16 skills.

## Install

    git clone https://github.com/ITlusions/ITL.Hermes.Marketplace
    hermes profile install ./ITL.Hermes.Marketplace/profiles/developer --alias

If you already have a profile called `developer`, try it under another name first: add `--name developer-test`.

## Plugins

Plugins are not bundled. Install and enable the ones you need:

    hermes -p developer plugins install claude-subscription-directsdk
    hermes -p developer plugins install github-copilot
    hermes -p developer plugins enable security-guidance

For Copilot, sign in once per profile with your own GitHub account:

    hermes -p developer auth add copilot

The default model runs through the claude-subscription-directsdk plugin, so install that one first
or choose another model with `hermes -p developer model`.

## Not included

Credentials, memories, sessions, cron jobs, command allowlists and local model providers.
