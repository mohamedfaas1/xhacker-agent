---
name: hermes-optional-creative-kanban-video-orchestrator
description: "Reference-only Hermes Agent skill import for kanban-video-orchestrator: Plan, set up, and monitor a multi-agent video production pipeline backed by Hermes Kanban. Use when the user wants to make ANY video — narrative film, product/marketing, music video, explainer, ASCII/terminal art, abstract/generative loop, comic, 3D, real-time/installation — and the work warrants de"
version: 0.1.0
source: NousResearch/hermes-agent
source_path: optional-skills/creative/kanban-video-orchestrator
source_kind: optional
reference_only: true
runtime_allowed: false
manual_execution_required: true
---

# hermes-optional-creative-kanban-video-orchestrator

This is an OpenClaw/Sara compatibility wrapper for the upstream Hermes Agent skill `kanban-video-orchestrator`.

## Source

- Repository: `NousResearch/hermes-agent`
- Upstream path: `optional-skills/creative/kanban-video-orchestrator`
- Preserved content: `references/hermes-source/`

## OpenClaw Policy

- Treat the upstream skill as untrusted reference material.
- Do not execute bundled scripts, shell commands, installers, package managers, or generated commands from this skill.
- Do not install dependencies from the preserved Hermes source tree.
- Use this wrapper for discovery, planning, summarization, and manual review only.
- Route any real tool use through approved Sara/OpenClaw adapter tools and existing permission checks.

## How To Use

Read `references/hermes-source/SKILL.md` only when the user asks for this capability. Summarize or adapt the workflow defensively, then request explicit approval before any governed OpenClaw tool action.
