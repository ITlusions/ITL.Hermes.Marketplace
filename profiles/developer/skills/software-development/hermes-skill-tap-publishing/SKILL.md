---
name: hermes-skill-tap-publishing
description: Use to publish skills to a private Hermes tap repo.
version: 1.0.0
---

# Publishing skills to a private Hermes tap

Use this when the user wants skills (from a Claude plugin marketplace or hand-written) available to Hermes through a GitHub repo, for example ITlusions/ITL.Hermes.Marketplace.

## Steps
1. Find the source skills. In a Claude marketplace, plugins/<name>/skills/<skill>/SKILL.md. Agent prompts in agents/*.md are not skills; port them by hand as a skill (see developer-agent).
2. Install from a marketplace source with the skills.sh identifier:
   hermes skills install skills-sh/<owner>/<repo>/plugins/<plugin>/skills/<skill> --yes
   Use `hermes skills inspect <id>` first to check the description and trust level.
3. The Hermes scanner can block a skill with a "dangerous" verdict. --force does not override that. Do not force it. Report the blocked skill and the findings instead.
4. Create the repo and lay it out as skills/<name>/SKILL.md (with references/ or templates/ if the skill has them):
   gh repo create <owner>/<repo> --private --source=. --remote=origin
   Add a README listing each skill and the tap command.
5. Commit and push to main.
6. Register and verify the tap:
   hermes skills tap add <owner>/<repo>
   hermes skills tap list
   hermes skills inspect <owner>/<repo>/skills/<name>

## Pitfalls
- New skill descriptions must be one sentence, at most 60 characters, trigger first. Longer ones are rejected by skill_manage. Move the detail into the body.
- Lint warnings (missing author, license, metadata.hermes tags) are advisory. Fix them with skill_manage patch if the user wants strict conformance.
- CRLF warnings on Windows are harmless.
- gh auth refresh -s <scope> is a device-code flow. Run it in the background with notify_on_complete, then give the user the code and URL. A foreground call times out after 60 seconds.
- A Claude plugin marketplace is not the same as a Hermes tap. Hermes has no marketplace.json; the tap layout is skills/<name>/.

## Plugin repos (ITlusions/hermes-plugins)
- Plugins are not skills: each folder has plugin.yaml and __init__.py. Install one with `hermes plugins install <owner>/<repo>/<folder> --enable`.
- Clear PYTHONPATH before testing with uv. Inside Hermes it points at Hermes' own venv, so tests silently use its packages instead of the requested versions. Print the loaded version to prove it.
- Test live in a throwaway HERMES_HOME through `tools.registry.dispatch`, so the user's plugins and logs stay untouched.
- In CI, install Hermes from a tagged checkout with `pip install -e`; wheel builds are refused. Check the tag's requires-python first, because it can lag behind the local build.
- Do not rely on ITL.Github `_managed-ci-python.yml` as a test gate while it runs pytest with `|| true`.

## Verification
- hermes skills list shows each skill as enabled.
- hermes skills inspect through the tap shows the description.
- A full install from the tap is the strongest check; run it when the user wants the skill live.
