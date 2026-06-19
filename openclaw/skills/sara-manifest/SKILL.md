---
name: sara-manifest
description: Compatibility stub for the canonical sara OpenClaw skill.
version: 1.0.0
---

# sara-manifest compatibility stub

## Purpose

Preserve older references to `sara-manifest` while delegating manifest search and inspection
behavior to the canonical `sara` skill in `openclaw/skills/sara/SKILL.md`.

## Allowed Actions

- Load as a compatibility contract.
- Direct manifest summary, search, quarantine, and detail requests to `sara`.

## Denied Actions

- Do not define independent manifest execution behavior.
- Do not execute, install, or promote imported archive contents.
- Do not bypass quarantine or manual review boundaries.

## Required Permissions

- Same as the canonical `sara` skill.

## Required Environment Variables

- Same as the canonical `sara` skill.

## Required Tools

- Use the canonical `sara` skill and its approved OpenClaw tools.

## Input Schema

```json
{"delegate_to": "sara", "action": "summary|list|search|quarantine|detail|skipped|failed"}
```

## Output Schema

```json
{"delegate_to": "sara", "status": "compatibility"}
```

## Safety Boundaries

This stub must not expand capabilities. Manifest access remains read-only under the canonical
`sara` contract and OpenClaw adapter permission model.
