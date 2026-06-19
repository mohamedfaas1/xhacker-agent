---
name: sara-n8n
description: Compatibility stub for the canonical sara OpenClaw skill.
version: 1.0.0
---

# sara-n8n compatibility stub

## Purpose

Preserve older references to `sara-n8n` while delegating signed workflow handling to the canonical
`sara` skill in `openclaw/skills/sara/SKILL.md`.

## Allowed Actions

- Load as a compatibility contract.
- Direct signed n8n workflow actions to `sara`.

## Denied Actions

- Do not define independent n8n behavior.
- Do not accept unsigned requests or arbitrary command actions.
- Do not treat network location as authentication.

## Required Permissions

- Same as the canonical `sara` skill.

## Required Environment Variables

- Same as the canonical `sara` skill.

## Required Tools

- Use the canonical `sara` skill and its approved OpenClaw tools.

## Input Schema

```json
{"delegate_to": "sara", "action": "scan|osint|status", "data": {}}
```

## Output Schema

```json
{"delegate_to": "sara", "status": "compatibility"}
```

## Safety Boundaries

This stub must not expand capabilities. All workflow requests must follow the canonical `sara`
contract and the OpenClaw adapter permission model.
