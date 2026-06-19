---
name: sara-core
description: Compatibility stub for the canonical sara OpenClaw skill.
version: 1.0.0
---

# sara-core compatibility stub

## Purpose

Preserve older references to `sara-core` while delegating all active behavior to the canonical
`sara` skill in `openclaw/skills/sara/SKILL.md`.

## Allowed Actions

- Load as a compatibility contract.
- Direct Sara reasoning, routing, and planning requests to `sara`.

## Denied Actions

- Do not define independent execution behavior.
- Do not bypass the canonical `sara` safety rules.
- Do not execute raw commands or tools directly.

## Required Permissions

- Same as the canonical `sara` skill.

## Required Environment Variables

- Same as the canonical `sara` skill.

## Required Tools

- Use the canonical `sara` skill and its approved OpenClaw tools.

## Input Schema

```json
{"delegate_to": "sara", "message": "string"}
```

## Output Schema

```json
{"delegate_to": "sara", "status": "compatibility"}
```

## Safety Boundaries

This stub must not expand capabilities. All requests must follow the canonical `sara` contract and
the OpenClaw adapter permission model.
