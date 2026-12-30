---
name: claude-plugin-to-hermes-port
description: Use when porting a Claude plugin agent or skill to Hermes.
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [Porting, Claude, Plugins, Skills, Migration]
    related_skills: [developer-agent, hermes-agent-skill-authoring, hermes-skill-tap-publishing]
---

# Porting a Claude plugin agent or skill to Hermes

## When to use
The user asks to port, convert, or migrate a Claude Code agent (agents/*.md), plugin skill (skills/*/SKILL.md), or plugin marketplace entry to Hermes.

## Steps
1. Find the source. Claude plugins live in two places on this machine:
   - ~/.claude/plugins/marketplaces/<marketplace>/plugins/<plugin>/  (git checkout, newest)
   - ~/.claude/plugins/cache/<marketplace>/<plugin>/<version>/       (versioned copies)
   Check the marketplace copy first. Its version in .claude-plugin/plugin.json is the one to cite. Find files with search_files target=files pattern "*<name>*".
2. Read the agent or skill file in full. Note the frontmatter fields: name, description, tools, model. Hermes skills only use name, description, and version. Drop tools and model and say so in the skill body.
3. Keep the body. Preserve the sections: purpose, when to use, process, conventions, quick reference, success criteria. Keep the team conventions verbatim (commit format, branch names, versioning format). Do not summarize these away. A condensed port lost the workflow examples and typical questions in an earlier pass, so keep those too.
4. Handle cross-skill references. If the source says "load skill X first", keep the instruction and check whether X exists as a Hermes skill. If not, say so in the body and ask the user where it lives. Do not silently drop it.
5. Handle scanner blocks. Hermes' skill scanner may block a skill that references another skill it does not allow, such as python-app-guidelines. Do not work around the scanner. Port the rest, note the omission in the body, and tell the user which content is missing.
6. Platform fixes. The Hermes terminal runs bash (git-bash) on Windows. Convert PowerShell-only steps to POSIX or add a warning that they need PowerShell. Keep both if both are needed.
7. Write the file to ~/AppData/Local/hermes/skills/<category>/<name>/SKILL.md, then run skill_view(name) to confirm it loads. Check that the frontmatter parses.
8. Do not publish to a tap or push to a repo without asking. Publishing is a separate step.

## Pitfalls
- A port that is much shorter than the source has lost content. Compare section headings with the source before you finish.
- Do not claim the port is "validated" unless skill_view returned the new content.
- Check for an existing local skill with the same name before writing. Overwriting a user-owned skill is off-limits unless the user asked for it.

## Reference
- Private tap for ITlusions: ITlusions/ITL.Hermes.Marketplace (skills/ directory, one SKILL.md per skill). Add with: hermes skills tap add ITlusions/ITL.Hermes.Marketplace
- Source plugin marketplace: ITlusions/ITL.Claude.PluginMarketplace (developer plugin v1.2.0 contains developer agent, cli-design, advanced-secure-programming, pulumi-kind-lifecycle, python-app-guidelines).
- Worked example: developer-agent (software-development), ported from plugins/developer/agents/developer.md.
