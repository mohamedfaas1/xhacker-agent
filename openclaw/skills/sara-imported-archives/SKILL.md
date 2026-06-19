---
name: sara-imported-archives
description: Compatibility stub for the canonical sara OpenClaw skill.
version: 1.0.0
---

# sara-imported-archives compatibility stub

## Purpose

Preserve older references to `sara-imported-archives` while delegating imported archive inventory
and review behavior to the canonical `sara` skill in `openclaw/skills/sara/SKILL.md`.

## Allowed Actions

- Load as a compatibility contract.
- Direct imported archive summary, search, quarantine, and detail requests to `sara`.

## Denied Actions

- Do not define independent archive execution behavior.
- Do not execute imported code or install dependencies from imported archives.
- Do not copy imported files into active runtime paths without explicit manual review.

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

This stub must not expand capabilities. Imported archive material remains untrusted reference data
under the canonical `sara` contract and OpenClaw adapter permission model.
