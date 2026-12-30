---
name: docs-svg-diagrams
description: Use when adding SVG diagrams to docs. Render and verify.
---
# SVG diagrams in ITL docs

Applies to repo docs and chart `docs/` folders alike: `docs/index.md`, numbered folders (`1-architecture/`, `2-configuration/`, ...) with `x.y-title.md` pages, and one shared `docs/images/`. Number each SVG after the page that uses it.

House style (reference: ITL.K8s `docs/3-authentication`, `docs/images/`):

- `docs/images/x.y-topic.svg`, referenced with alt text, followed by `<details><summary>Text version of the diagram</summary>`, blank line, fenced ASCII, blank line, `</details>`.
- Self-contained SVG: Arial, explicit white background rect (GitHub dark mode), viewBox, title and desc.
- Dashed means planned only, with a legend. Show optional parts by colour or a label, so dashed stays unambiguous.
- Check each box and arrow against templates and values; check runtime flows against the application source.

Workflow:

- Generate the SVGs with one small Python script (box/arrow/text helpers) so layout fixes are cheap.
- Render: `msedge.exe --headless=new --screenshot=<png> --window-size=W,H --hide-scrollbars file:///<svg>`, then look with vision_analyze. XML validation does not catch arrows hidden under later boxes; draw connectors after the containers they cross.
- Run scripts from a fresh subfolder of the scratch dir: stray files there (e.g. `bisect.py`) shadow stdlib modules.
- Keep each edited Markdown file's line endings, then check relative links.
