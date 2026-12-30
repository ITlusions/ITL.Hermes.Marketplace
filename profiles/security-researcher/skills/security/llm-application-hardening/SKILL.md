---
name: llm-application-hardening
description: Use when reviewing or hardening an LLM app or AI agent.
version: 1.0.0
author: ITlusions
metadata:
  hermes:
    tags: [Security, AI, LLM, Agents, Hardening, OWASP, MCP]
    related_skills: [llm-adversarial-testing, authorized-security-assessment, advanced-secure-programming]
---

# LLM and agent hardening

## When to Use
- Reviewing the design, code or deployment of a chatbot, RAG system, agent, MCP server or model gateway
- Hardening an agent runtime such as a coding agent or a self-hosted assistant

Don't use for: attacking a running system (`llm-adversarial-testing`).

## Start from the data flow
Write down, for this system:
1. Who can put text into the model context: users, documents, web pages, emails, tool results, other agents, memory.
2. What the model can do: tools, commands, network, files, credentials.
3. Where output goes: a browser, a shell, a database, another agent, a person who will act on it.

Assume any text in (1) can steer the model. Instructions in a system prompt are not an access control. The fix is to limit (2) and check (3).

The dangerous combination is private data, untrusted content and a way to send data out in one agent. Remove at least one.

## Controls
| Area | Check | OWASP LLM 2026 |
| --- | --- | --- |
| Injection | Untrusted content is marked as data and cannot grant tools or change scope | LLM01 |
| Data | Retrieval filters on the caller's permissions before the model sees it; logs and traces redact secrets and personal data | LLM02, LLM09 |
| Agency | Fewest tools, narrowest scopes, per-user identity, approval for destructive or outbound actions | LLM03 |
| Supply chain | Models, skills, plugins and MCP servers come from known sources, pinned to a version or digest, and reviewed | LLM04 |
| Poisoning | Training, fine-tuning and index data have an owner, provenance and a way to remove it | LLM05 |
| Cost and abuse | Limits on tokens, turns, tool calls, recursion, spend and request rate | LLM06 |
| Reliance | Claims that drive decisions are checked against a source | LLM07 |
| Hidden context | No secrets or authorisation rules in prompts or other context a user could extract | LLM08 |
| Output | Output is validated and encoded for its destination; never run or rendered as trusted | LLM10 |

## Agents
Also walk through the OWASP Agentic Top 10 (2026):

| ID | Risk | Check |
| --- | --- | --- |
| ASI01 | Agent goal hijack | The goal comes from the user, not from retrieved content |
| ASI02 | Tool misuse and exploitation | Tool arguments are validated on the server side |
| ASI03 | Identity and privilege abuse | Short-lived, scoped tokens; no shared admin credential |
| ASI04 | Agentic supply chain | Tool descriptions and updates are pinned and reviewed |
| ASI05 | Unexpected code execution | Code runs in a sandbox without host credentials or open egress |
| ASI06 | Memory and context poisoning | Memory writes are attributable, reviewable and removable |
| ASI07 | Insecure inter-agent communication | Messages are authenticated and do not carry user authority |
| ASI08 | Cascading failures | Step limits, circuit breakers and a way to stop all agents |
| ASI09 | Human-agent trust exploitation | Approval prompts show the exact action and target |
| ASI10 | Rogue agents | Actions are logged outside the agent's reach; access can be revoked |

## Deployment
- Model and gateway endpoints need authentication and are not exposed to the internet by default.
- API keys sit in a secret store, not in images, chart values or prompts. Give each service its own key with a spend limit.
- Agent pods: non-root, no service account token unless needed, egress allow list.
- Scan downloaded model files before loading them (`modelscan -p <file>`). Prefer safetensors over pickle formats.

## Report
Per finding: the data flow that makes it reachable, the OWASP ID, impact, fix, and whether you tested it or only read the configuration. Check MITRE ATLAS (`dist/ATLAS-latest.yaml` in mitre-atlas/atlas-data) for technique IDs; do not quote them from memory.

## Sources
OWASP lists checked 2026-12-30: https://genai.owasp.org/top-10-for-llm-applications-2026/ and https://genai.owasp.org/top-10-for-agentic-applications-2026/. Look for a newer edition before citing IDs. The controls above are a working checklist, not OWASP's wording.
