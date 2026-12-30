# security-researcher profile

Hermes profile for authorized security work and lab practice.

| Skill | Use |
| --- | --- |
| authorized-security-assessment | Scope, method and report for any test |
| security-audit | Read-only audit of repositories and running images |
| secret-scan-triage | Classify gitleaks hits without leaking values |
| advanced-secure-programming | Token lifecycle, supply chain, threat modelling |
| llm-application-hardening | Review and harden LLM apps and agents (OWASP LLM and Agentic Top 10) |
| llm-adversarial-testing | Red team your own LLM apps with garak, promptfoo, PyRIT and modelscan |
| x86-ret2win-lab | 32-bit stack overflow on a self-built binary |
| x64-modern-stack-lab | The same on x86-64 with modern mitigations |
| orchestration | Plan and delegate work |

## Install

    git clone https://github.com/ITlusions/ITL.Hermes.Marketplace
    hermes profile install ./ITL.Hermes.Marketplace/profiles/security-researcher --alias

## Plugins

Not bundled. Install the default model provider and the two reasoning plugins from this marketplace:

    hermes -p security-researcher plugins install claude-subscription-directsdk
    hermes -p security-researcher plugins install ITlusions/ITL.Hermes.Marketplace/plugins/structured-reasoning
    hermes -p security-researcher plugins install ITlusions/ITL.Hermes.Marketplace/plugins/decision-log
    hermes -p security-researcher plugins enable security-guidance

structured-reasoning needs ANTHROPIC_API_KEY and writes each question and answer to a log file,
so keep target details and secrets out of it.

## Before you start

- Keep command approvals on. Do not add recursive delete or force push to the allowlist.
- Use a test cluster or lab VM for anything intrusive.
