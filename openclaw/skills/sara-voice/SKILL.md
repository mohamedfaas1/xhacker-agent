---
name: sara-voice
description: Compatibility stub for the canonical sara OpenClaw skill.
version: 1.0.0
---

# sara-voice compatibility stub

## Purpose

Preserve older references to `sara-voice` while delegating voice transcript routing and safety
confirmation behavior to the canonical `sara` skill in `openclaw/skills/sara/SKILL.md`.

## Allowed Actions

- Load as a compatibility contract.
- Direct voice transcript and response-routing requests to `sara`.

## Denied Actions

- Do not define independent voice execution behavior.
- Do not treat wake-word or transcript input as identity proof.
- Do not execute dangerous actions from voice without adapter approval.

## Required Permissions

- Same as the canonical `sara` skill.

## Required Environment Variables

- Same as the canonical `sara` skill.

## Required Tools

- Use the canonical `sara` skill and its approved OpenClaw tools.

## Input Schema

```json
{"delegate_to": "sara", "transcript": "string", "channel": "voice"}
```

## Output Schema

```json
{"delegate_to": "sara", "status": "compatibility"}
```

## Safety Boundaries

This stub must not expand capabilities. All voice requests must follow the canonical `sara`
contract and the OpenClaw adapter permission model.
