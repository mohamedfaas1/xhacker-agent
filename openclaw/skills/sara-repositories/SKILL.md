---
name: sara-repositories
description: Compatibility stub for Sara repository catalog search and read-only reference routing.
version: 1.0.0
---

# sara-repositories compatibility stub

## Purpose

Preserve explicit repository-catalog routing while delegating repository, skill, tool-candidate,
fallback, and risk-policy lookup behavior to the canonical `sara` skill.

## Allowed Actions

- Search read-only repository custody metadata through `sara.repository_catalog`.
- Find reference-only skills, tool candidates, fallback sources, and risk policy entries.
- Recommend manual review before any repository content is promoted into runtime tools.

## Denied Actions

- Do not execute code from submodules.
- Do not install dependencies from submodules.
- Do not add whole repositories to runtime allowlists.
- Do not target public systems without written authorization.
- Do not bypass OpenClaw permissions, sandbox checks, or audit logging.

## Required Permissions

- Same as the canonical `sara` skill.
- Repository catalog lookup is low-risk read-only metadata access.
- Runtime promotion requires a separate manual review and sandbox validation path.

## Required Environment Variables

- Same as the canonical `sara` skill.

## Required Tools

- `sara.repository_catalog`

## Input Schema

```json
{
  "delegate_to": "sara",
  "tool": "sara.repository_catalog",
  "action": "summary|find_skill|find_reference_source|find_tool_candidate|route_fallback|execution_allowed|risk_policy",
  "query": ""
}
```

## Output Schema

```json
{
  "delegate_to": "sara",
  "status": "compatibility",
  "reference_only": true
}
```

## Safety Boundaries

This stub must not expand runtime execution. Repository sources are reference-only by default,
and candidates remain non-executable until approved through code review, dependency review,
license review, safety review, and sandbox testing.
