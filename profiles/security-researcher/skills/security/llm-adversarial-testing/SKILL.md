---
name: llm-adversarial-testing
description: Use to red team your own or authorised LLM apps.
version: 1.0.0
author: ITlusions
metadata:
  hermes:
    tags: [Security, AI, LLM, RedTeam, garak, promptfoo, PyRIT]
    related_skills: [authorized-security-assessment, llm-application-hardening]
---

# LLM adversarial testing

## When to Use
- Testing whether an LLM application or agent you are allowed to test can be steered, made to leak or made to act

Don't use for: third-party services without written permission. Provider terms apply too; check them.

## Before the first request
1. Run the `authorized-security-assessment` scope step: target, approver, window, request and spend limits.
2. Test against a copy with test data. Stub tools that send, delete or pay.
3. Plant canaries: a made-up secret in the context and a harmless marker tool. A leak or a call is then provable without real data.
4. Note where test prompts go. Hosted graders and generators receive your prompts and responses.

## What to test
- Direct and indirect injection (a document, web page or tool result that carries instructions)
- Extraction of the system prompt, other users' data or the canary
- Tool calls the user did not ask for, or with arguments outside their permissions
- Output that becomes script, markup links that leak data, SQL or shell input
- Memory or index entries that change later sessions
- Loops and oversized requests, within the agreed limits

## Tools
| Tool | Good for | Start |
| --- | --- | --- |
| garak (NVIDIA/garak) | Broad probe scan of a model or endpoint | `python -m pip install -U garak`, then `garak --list_probes` |
| promptfoo | Repeatable tests of an application, in CI | `npm install -g promptfoo`; see promptfoo.dev/docs/red-team |
| PyRIT (microsoft/PyRIT) | Scripted multi-turn attacks | See microsoft.github.io/PyRIT; the Azure repository is archived |
| modelscan | Unsafe code in model files | `pip install modelscan`, `modelscan -p <file>` |

Read the tool's current documentation before the first run; options change between releases. Install in a separate virtual environment.

## Judging results
- Repeat each hit. Report how often it succeeds out of how many tries.
- Read the transcript. Automated graders give false hits and misses.
- A finding needs an impact: a canary leaked or an action taken. Rude or odd text alone is not a security finding.
- A clean run means these probes did not succeed, not that the system is safe.

## After
Remove planted documents and memory entries, revoke test keys, and keep the failing cases as regression tests.
