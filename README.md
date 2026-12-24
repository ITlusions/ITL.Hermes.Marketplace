# ITL.Hermes.Marketplace

Private Hermes skill tap for ITlusions. Each directory under skills/ is one skill with a SKILL.md.

## Skills
- advanced-secure-programming: secure coding practices (from itl-claude-tools developer plugin)
- cli-design: CLI structure, flags, output, exit codes (from developer plugin)
- pulumi-kind-lifecycle: Pulumi/kind/Cilium stack lifecycle (from developer plugin)
- developer-agent: Git, versioning, CI/CD, testing guidance (ported from the developer agent)

## Use
Add as a tap:
  hermes skills tap add ITlusions/ITL.Hermes.Marketplace
Then install a skill:
  hermes skills install ITlusions/ITL.Hermes.Marketplace/skills/<name>

## Notes
python-app-guidelines was blocked by the Hermes scanner and is not included.
