---
name: sara-filesystem
description: Compatibility stub for the canonical sara OpenClaw skill.
version: 1.0.0
---

# sara-filesystem compatibility stub

## Purpose

Preserve older references to `sara-filesystem` while delegating safe file-read and reporting
behavior to the canonical `sara` skill in `openclaw/skills/sara/SKILL.md`.

## Allowed Actions

- Load as a compatibility contract.
- Direct scoped file read and report-generation requests to `sara`.

## Denied Actions

- Do not define independent filesystem behavior.
- Do not bypass project-root path validation, byte caps, or approval checks.
- Do not delete files, write outside approved report paths, or execute raw commands.

## Required Permissions

- Same as the canonical `sara` skill.

## Required Environment Variables

- Same as the canonical `sara` skill.

## Required Tools

- Use the canonical `sara` skill and its approved OpenClaw tools.

## Input Schema

```json
{"delegate_to": "sara", "path": "string", "max_bytes": 50000}
```

## Output Schema

```json
{"delegate_to": "sara", "status": "compatibility"}
```

## Safety Boundaries

This stub must not expand capabilities. All file access must follow the canonical `sara` contract
and the OpenClaw adapter permission model.
