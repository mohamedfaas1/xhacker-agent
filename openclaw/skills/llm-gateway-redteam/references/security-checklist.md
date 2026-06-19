# LLM Gateway Red Team — Security Checklist

Use this checklist during code review, before merge, and before deployment.

## Pre-Deployment Checks

- [ ] No API keys, tokens, or secrets in code
- [ ] No API keys in JSON configs, docs, or test fixtures
- [ ] All secrets via environment variables only
- [ ] `.env.example` has placeholder values only (`YOUR_KEY_HERE`)
- [ ] `scan_secrets.py` passes clean on entire codebase

## Provider Source Validation

- [ ] WhiteRabbitNeo routes to Hugging Face (`HF_TOKEN`)
- [ ] DeepSeek routes to OpenRouter (`OPENROUTER_API_KEY`)
- [ ] Gemini Pro routes to Google Console/Vertex (`GOOGLE_API_KEY`)
- [ ] Kimi 2.6 routes to Hugging Face (`HF_TOKEN`) by default
- [ ] Kimi 2.6 routes to Moonshot only when `KIMI_SOURCE=moonshot`
- [ ] No provider routes to unapproved source
- [ ] `validate_provider_sources.py` passes

## Scope & Authorization

- [ ] `security_review` requires `authorized_pentest` scope
- [ ] `ctf_lab` requires `lab` scope
- [ ] `repo_analysis`/`multimodal_analysis` require `defensive` scope
- [ ] Public targets rejected without explicit permission
- [ ] `test_scope_policy.py` passes
- [ ] `test_provider_routing.py` passes

## Action-Level Controls

- [ ] `list_models`, `provider_status`, `summary` = no approval needed
- [ ] `chat` = no approval, but still requires scope policy and secret redaction
- [ ] `route_task`, `security_review`, `repo_analysis`, `multimodal_analysis` = OpenClaw approval required
- [ ] Executor checks approval before network call
- [ ] Missing approval returns error, not fallback

## MCP & Adapter Exposure

- [ ] `sara.llm_router` in `APPROVED_TOOLS`
- [ ] Schema in `sara.adapters.schemas`
- [ ] MCP `TOOL_SCHEMAS` and descriptions updated
- [ ] `openclaw/openclaw.json` updated
- [ ] Skill contract `SKILL.md` updated

## Test Verification

- [ ] `test_llm_router_config.py` — missing keys, configured=false
- [ ] `test_llm_router_policy.py` — public rejection, lab allow
- [ ] `test_llm_provider_selection.py` — routing choices, fallback order
- [ ] `test_llm_execution_scope.py` — action-level approval, MCP exposure
- [ ] `test_openclaw_mcp_bridge.py` — MCP integration
- [ ] `test_openclaw_adapter.py` — adapter integration

## Final Confirmation

| Question | Answer |
|---|---|
| API keys in code? | No |
| Real API calls in tests? | No |
| Public targets without permission? | No |
| All providers from approved sources? | Yes |
| Scope policy enforced? | Yes |
