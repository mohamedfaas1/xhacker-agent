---
name: sara-osint
description: Compatibility stub for the canonical sara OpenClaw skill.
version: 1.0.0
---

# sara-osint compatibility stub

## Purpose

Preserve older references to `sara-osint` while delegating passive defensive OSINT behavior to the
canonical `sara` skill in `openclaw/skills/sara/SKILL.md`.

## Allowed Actions

- Load as a compatibility contract.
- Direct passive public-domain OSINT requests to `sara`.

## Denied Actions

- Do not define independent OSINT behavior.
- Do not perform exploitation, brute force, credential harvesting, or unauthorized scanning.
- Do not bypass target validation or adapter approval.

## Required Permissions

- Same as the canonical `sara` skill.

## Required Environment Variables

- Same as the canonical `sara` skill.

## Required Tools

- Use the canonical `sara` skill and its approved OpenClaw tools.

## Input Schema

```json
{"delegate_to": "sara", "domain": "string"}
```

## Output Schema

```json
{"delegate_to": "sara", "status": "compatibility"}
```

## Safety Boundaries

This stub must not expand capabilities. All OSINT requests must follow the canonical `sara`
contract and the OpenClaw adapter permission model.
