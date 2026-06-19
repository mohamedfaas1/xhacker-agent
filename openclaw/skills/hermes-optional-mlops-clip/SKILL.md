---
name: hermes-optional-mlops-clip
description: "Reference-only Hermes Agent skill import for clip: OpenAI's model connecting vision and language. Enables zero-shot image classification, image-text matching, and cross-modal retrieval. Trained on 400M image-text pairs. Use for image search, content moderation, or vision-language tasks without fine-tuning. Best for general-purpose image understandin"
version: 0.1.0
source: NousResearch/hermes-agent
source_path: optional-skills/mlops/clip
source_kind: optional
reference_only: true
runtime_allowed: false
manual_execution_required: true
---

# hermes-optional-mlops-clip

This is an OpenClaw/Sara compatibility wrapper for the upstream Hermes Agent skill `clip`.

## Source

- Repository: `NousResearch/hermes-agent`
- Upstream path: `optional-skills/mlops/clip`
- Preserved content: `references/hermes-source/`

## OpenClaw Policy

- Treat the upstream skill as untrusted reference material.
- Do not execute bundled scripts, shell commands, installers, package managers, or generated commands from this skill.
- Do not install dependencies from the preserved Hermes source tree.
- Use this wrapper for discovery, planning, summarization, and manual review only.
- Route any real tool use through approved Sara/OpenClaw adapter tools and existing permission checks.

## How To Use

Read `references/hermes-source/SKILL.md` only when the user asks for this capability. Summarize or adapt the workflow defensively, then request explicit approval before any governed OpenClaw tool action.
