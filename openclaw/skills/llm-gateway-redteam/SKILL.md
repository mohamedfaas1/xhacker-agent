---
name: llm-gateway-redteam
description: Red-team security validation for Multi-Model LLM Gateway implementations. Use when reviewing, auditing, or testing LLM router code that integrates multiple providers (Kimi, WhiteRabbitNeo, DeepSeek, Gemini) through Sara/OpenClaw adapters. Covers secret leakage detection, provider source validation, scope policy enforcement, action-level approval verification, and MCP/adapter exposure checks. Triggers on security review requests for LLM gateways, provider routing code, API key management, or when implementing sara.llm_router.
---

# LLM Gateway Red Team Security

Red-team security validation toolkit for multi-provider LLM gateways integrated with Sara/OpenClaw.

## Provider Sources (Approved)

| Provider | Source | Key Variable |
|---|---|---|
| **Kimi 2.6** | Hugging Face Router by default, Moonshot explicit mode optional | `HF_TOKEN` or `KIMI_API_KEY` + `KIMI_BASE_URL` |
| **WhiteRabbitNeo** | Hugging Face | `HF_TOKEN` |
| **DeepSeek** | OpenRouter | `OPENROUTER_API_KEY` |
| **Gemini Pro** | Google Console | `GOOGLE_API_KEY` |

**No other sources permitted.** Kimi may use Hugging Face Router first or explicit Moonshot mode only; each other provider must route to its approved source exclusively.

## Scope Policy

```
authorized_pentest → security_review only
lab                → ctf_lab, code_generation, reasoning
defensive          → repo_analysis, multimodal_analysis
general            → chat, fallback (no approval)
```

Public targets rejected without explicit permission. Action-level approval required before any network call to sensitive actions.

## Workflow

1. **Secret scan**: Run `scripts/scan_secrets.py` on codebase
2. **Source validation**: Run `scripts/validate_provider_sources.py` to verify approved sources
3. **Scope validation**: Run `scripts/test_scope_policy.py` to check scope enforcement
4. **Routing validation**: Run `scripts/test_provider_routing.py` to verify routing table
5. **Checklist review**: Use `references/security-checklist.md` for final review

## Routing Table

| Task | Primary | Fallback | Approval |
|---|---|---|---|
| `security_review` | WhiteRabbitNeo | DeepSeek | Yes |
| `ctf_lab` | WhiteRabbitNeo | DeepSeek | Yes |
| `code_generation` | DeepSeek | — | Yes |
| `reasoning` | DeepSeek | — | Yes |
| `repo_analysis` | Kimi | — | Yes |
| `multimodal_analysis` | Gemini | — | Yes |
| `chat` | Kimi | DeepSeek | No |
| `fallback_general` | DeepSeek | Kimi | No |

## Action-Level Controls

- **Non-network (safe)**: `list_models`, `provider_status`, `summary` — no approval
- **Requires OpenClaw approval**: `route_task`, `security_review`, `repo_analysis`, `multimodal_analysis`
- **General network action**: `chat` — no approval, but still requires scope policy and secret redaction.
- **Missing approval** = hard error, no graceful fallback

## Scripts

### scan_secrets.py
Detect hardcoded API keys, tokens, and credentials. Scan entire codebase.

```bash
python scripts/scan_secrets.py <path> [--format json]
```

### validate_provider_sources.py
Verify each provider routes to approved source only.

```bash
python scripts/validate_provider_sources.py <path> [--format json]
```

### test_scope_policy.py
Validate scope enforcement and dangerous pattern detection.

```bash
python scripts/test_scope_policy.py <path> [--format json]
```

### test_provider_routing.py
Validate routing table correctness and task-scope mapping.

```bash
python scripts/test_provider_routing.py [--format json]
python scripts/test_provider_routing.py --task security_review --scope authorized_pentest
```

## References

- **Security checklist**: See `references/security-checklist.md` — use for every code review and pre-deployment
- **Threat model**: See `references/threat-model.md` — provider hijacking, secret leakage, scope escalation, action bypass, MCP exposure
- **Environment variables**: See `references/env-vars.md` — complete env var reference per provider

## Mandatory Answers

| Question | Answer |
|---|---|
| API keys in code? | **No** |
| Real API calls in tests? | **No** |
| Public targets without permission? | **No** |
| All providers from approved sources? | **Yes** |
