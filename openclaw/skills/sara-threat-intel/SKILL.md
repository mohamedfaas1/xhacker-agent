---
name: sara-threat-intel
description: Compatibility stub for the canonical sara OpenClaw skill.
version: 1.0.0
---

# sara-threat-intel compatibility stub

## Purpose

Preserve older references to `sara-threat-intel` while delegating defensive enrichment behavior to
the canonical `sara` skill in `openclaw/skills/sara/SKILL.md`.

## Allowed Actions

- Load as a compatibility contract.
- Direct approved defensive indicator enrichment requests to `sara`.

## Denied Actions

- Do not define independent threat-intel behavior.
- Do not disclose API keys, enumerate unauthorized assets, or automate abuse.
- Do not bypass provider availability checks or adapter approval.

## Required Permissions

- Same as the canonical `sara` skill.

## Required Environment Variables

- Same as the canonical `sara` skill.

## Required Tools

- Use the canonical `sara` skill and its approved OpenClaw tools.

## Input Schema

```json
{"delegate_to": "sara", "indicator": "string", "indicator_type": "domain|ip|url|hash"}
```

## Output Schema

```json
{"delegate_to": "sara", "status": "compatibility"}
```

## Safety Boundaries

This stub must not expand capabilities. All enrichment requests must follow the canonical `sara`
contract and the OpenClaw adapter permission model.
