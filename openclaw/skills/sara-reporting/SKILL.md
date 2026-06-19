---
name: sara-reporting
description: Compatibility stub for the canonical sara OpenClaw skill.
version: 1.0.0
---

# sara-reporting compatibility stub

## Purpose

Preserve older references to `sara-reporting` while delegating defensive report generation to the
canonical `sara` skill in `openclaw/skills/sara/SKILL.md`.

## Allowed Actions

- Load as a compatibility contract.
- Direct evidence-based report-generation requests to `sara`.

## Denied Actions

- Do not define independent reporting behavior.
- Do not fabricate findings or embed secrets in reports.
- Do not write reports outside approved paths.

## Required Permissions

- Same as the canonical `sara` skill.

## Required Environment Variables

- Same as the canonical `sara` skill.

## Required Tools

- Use the canonical `sara` skill and its approved OpenClaw tools.

## Input Schema

```json
{"delegate_to": "sara", "title": "string", "sections": []}
```

## Output Schema

```json
{"delegate_to": "sara", "status": "compatibility"}
```

## Safety Boundaries

This stub must not expand capabilities. All reporting requests must follow the canonical `sara`
contract and the OpenClaw adapter permission model.
