# ITL.Hermes.Marketplace

Private Hermes marketplace for ITlusions: skills (a skill tap) and agent plugins.
Each directory under skills/ is one skill with a SKILL.md. Each directory under plugins/ is one plugin.

## Skills
- advanced-secure-programming: secure coding practices (from itl-claude-tools developer plugin)
- cli-design: CLI structure, flags, output, exit codes (from developer plugin)
- pulumi-kind-lifecycle: Pulumi/kind/Cilium stack lifecycle (from developer plugin)
- developer-agent: Git, versioning, CI/CD, testing guidance (ported from the developer agent)
- orchestration: plan, delegate in parallel waves, integrate and verify with delegate_task

## Plugins
| Plugin | Tool | What it does |
| --- | --- | --- |
| structured-reasoning | structured_reasoning | Answers a question with a fixed five-step procedure and logs each run to runs.jsonl |
| decision-log | record_decision | Records the decision taken after a run, linked by run_id, in decisions.jsonl |
| role-developer | none | The developer persona and its 16 skills as a managed plugin; update with `hermes plugins update role-developer` |

## Profiles
| Profile | What it is for |
| --- | --- |
| developer | Git, CI/CD, testing, secure coding, Helm, Pulumi and Kubernetes. See [profiles/developer](profiles/developer/README.md) |
| developer-generic | Generic development on infra, helm-charts and IaC with team conventions. See [profiles/developer-generic](profiles/developer-generic/README.md) |
| security-researcher | Authorized security testing, audits and exploitation labs. See [profiles/security-researcher](profiles/security-researcher/README.md) |
| nexustrade | Trading analysis with risk rules and calculators, read-only towards the broker. See [profiles/nexustrade](profiles/nexustrade/README.md) |

## Use
Private repo: set GITHUB_TOKEN (read-only Contents access) in the Hermes .env file.

Add as a tap:
  hermes skills tap add ITlusions/ITL.Hermes.Marketplace
Then install a skill:
  hermes skills install ITlusions/ITL.Hermes.Marketplace/<name>

Install a plugin (your local Git needs access to this repo):
  hermes plugins install ITlusions/ITL.Hermes.Marketplace/plugins/<name>
  hermes plugins enable <name>

structured-reasoning needs ANTHROPIC_API_KEY. Logs go to %LOCALAPPDATA%\hermes\reasoning-log
unless HERMES_REASONING_LOG_DIR is set. Its live model calls are not tested yet.

## Notes
python-app-guidelines was blocked by the Hermes scanner and is not included.
