# LLM Gateway Red Team — Threat Model

## Provider Source Hijacking

An attacker modifies source configs to redirect traffic to attacker-controlled endpoints.

- **Mitigation**: `validate_provider_sources.py` enforces approved sources per provider
- **WhiteRabbitNeo**: Hugging Face only
- **DeepSeek**: OpenRouter only
- **Gemini**: Google Console/Vertex only
- **Kimi**: Hugging Face by default, Moonshot only when explicitly selected

## Secret Leakage

API keys embedded in code, logs, or test fixtures.

- **Mitigation**: `scan_secrets.py` detects patterns before commit
- **No secrets in**: code, JSON, docs, examples, audit logs, fixtures
- **Only via**: environment variables

## Scope Escalation

Attacker uses security tasks against unauthorized/public targets.

- **Mitigation**: `test_scope_policy.py` validates scope enforcement
- **Lab only**: ctf_lab, code_generation, reasoning
- **Defensive only**: repo_analysis, multimodal_analysis
- **Authorized pentest only**: security_review
- **General**: chat, fallback (no approval needed)

## Action-Level Bypass

Attacker calls sensitive actions without OpenClaw approval.

- **Mitigation**: `test_execution_scope.py` validates approval checks
- **Non-network**: list_models, provider_status, summary (safe)
- **No approval**: chat in general scope
- **Requires approval**: route_task, security_review, repo_analysis, multimodal_analysis
- **Missing approval** = hard error, no graceful fallback

## MCP/Adapter Exposure

Unapproved tool exposed through MCP bridge or Sara adapter.

- **Mitigation**: `sara.llm_router` in `APPROVED_TOOLS` only
- **MCP schema** updated with descriptions
- **Adapter schemas/executors** wired
- **Skill contract** updated with safe scopes and env vars
