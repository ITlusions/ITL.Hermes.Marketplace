"""Developer role: a persona in the system prompt and the developer skills, delivered as one plugin."""

from pathlib import Path

PLUGIN_DIR = Path(__file__).parent


def register(ctx):
    """Register the persona section and every skill directory below skills/."""
    persona = (PLUGIN_DIR / "persona.md").read_text(encoding="utf-8").strip()
    ctx.register_system_prompt_section("role-developer.persona", persona)
    for skill_file in sorted(PLUGIN_DIR.glob("skills/*/SKILL.md")):
        ctx.register_skill(skill_file.parent.name, skill_file)
