---
name: authorized-security-assessment
description: Use before testing any system. Scope, method, reporting.
version: 1.0.0
author: ITlusions
metadata:
  hermes:
    tags: [Security, Pentest, Scope, Reporting]
    related_skills: [security-audit, secret-scan-triage, advanced-secure-programming]
---

# Authorized security assessment

## When to Use
- Testing, scanning or probing any application, host, cluster or account
- Writing up what such a test found

Don't use for: exercises on binaries you built yourself, or reviewing code you were asked to fix.

## 1. Agree the scope
Get these from the user and write them at the top of the report. If one is missing, ask. Do not guess.

| Item | Question |
| --- | --- |
| Targets | Which hosts, URLs, namespaces or repositories? |
| Authority | Who owns them and who approved the test? |
| Allowed | Read-only, active scanning, or exploitation? |
| Excluded | What must not be touched? |
| Window | When may the test run? |
| Contact | Who to tell when something breaks or looks already compromised? |

Shared cloud services have their own testing rules. Check them before testing anything hosted there.

## 2. Test, least intrusive first
1. Read the configuration and code you have access to.
2. Inventory: versions, images, exposed endpoints, identities and permissions.
3. Scan with rate limits. For repositories and images use the security-audit skill.
4. Prove a finding with the smallest harmless demonstration. Stop there: no bulk data, no persistence, no lateral movement unless the scope names it.

Keep a log of each command, its target and the time, so the owner can match it with their own logs.

## 3. Clean up
Remove everything the test created (accounts, files, pods, tokens) and list anything you could not remove.

## 4. Report
Per finding: title, severity with the reason, affected target, reproduction steps, evidence without secret values, impact and fix.
Also list what was tested without findings and what was not tested.

## Stop and tell the user
- A target turns out to be outside the scope
- You find signs of an earlier compromise
- A test affects availability or real data
