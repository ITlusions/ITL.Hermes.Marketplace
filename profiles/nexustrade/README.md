# nexustrade profile

Hermes profile for quantitative trading analysis: a 7-step framework, portfolio review, adversarial risk review and
risk calculators. It is read-only towards any broker and gives educational analysis, not financial advice.

## Install

    git clone https://github.com/ITlusions/ITL.Hermes.Marketplace
    hermes profile install ./ITL.Hermes.Marketplace/profiles/nexustrade
    hermes -p nexustrade plugins install claude-subscription-directsdk
    hermes -p nexustrade chat

## What is in it

| Skill | Use |
| --- | --- |
| `nexustrade` | The framework, risk rules and `scripts/calc.py` |
| `nexustrade-analyst` | Analysis of one ticker |
| `nexustrade-portfolio` | Positions, P&L, break-even and the trade journal |
| `nexustrade-risk` | Challenges a trade plan |
| `analyze`, `compare`, `position`, `size`, `journal`, `watchlist` | Slash commands |
| `nexustrade-cli` | Needs the separate `nexustrade` package and a broker CLI, which are not published |
| `braincell-cache` | Looks up earlier analyses and saves new ones in your BrainCell cache folder |

Trade records are kept in the profile under `workspace/nexustrade/` and are not part of this distribution.

## BrainCell cache

The profile looks for a cache folder at `~/.itl/braincell-cache`; set `BRAINCELL_CACHE` to use another one. The index is
rebuilt only if the folder has `.github/scripts/rebuild-cache-index.ps1`. See also
[ITL.BrainCell](https://github.com/ITlusions/ITL.BrainCell).
