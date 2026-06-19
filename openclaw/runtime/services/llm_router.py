"""sara.llm_router - Multi-provider LLM routing service.

Routes AI tasks to approved providers (Kimi, DeepSeek, WhiteRabbitNeo,
Gemini) through their configured backends. Never logs or stores API keys.
"""

from __future__ import annotations

import json
import os
import ssl
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from openclaw.runtime import audit
from openclaw.runtime.config import (
    has_env, env_str, kimi_source, gemini_backend,
    llm_default_timeout, provider_availability,
)

APPROVED_ACTIONS = {"chat", "route_task", "security_review", "repo_analysis",
                    "multimodal_analysis", "summary", "list_models",
                    "provider_status", "code_review", "vulnerability_analysis"}

SCOPE_POLICY = {
    "general": {"chat", "summary", "list_models", "provider_status"},
    "defensive": {"repo_analysis", "multimodal_analysis", "code_review"},
    "lab": {"code_review", "vulnerability_analysis", "chat"},
    "authorized_pentest": {"security_review"},
}

PROVIDER_MODELS: dict[str, dict[str, str]] = {
    "kimi_hf": {
        "model": "moonshotai/Kimi-K2.6",
        "base_url": "https://router.huggingface.co/v1",
        "env_key": "HF_TOKEN",
    },
    "kimi_moonshot": {
        "model": "moonshot-v1-128k",
        "base_url": "https://api.moonshot.cn/v1",
        "env_key": "KIMI_API_KEY",
    },
    "deepseek_hf": {
        "model": "deepseek-ai/DeepSeek-V4-Pro",
        "base_url": "https://router.huggingface.co/v1",
        "env_key": "HF_TOKEN",
    },
    "deepseek_openrouter": {
        "model": "deepseek/deepseek-v3.2",
        "base_url": "https://openrouter.ai/api/v1",
        "env_key": "OPENROUTER_API_KEY",
    },
    "whiterabbitneo": {
        "model": "WhiteRabbitNeo/WhiteRabbitNeo-33B-v1",
        "base_url": "https://router.huggingface.co/v1",
        "env_key": "HF_TOKEN",
    },
    "gemini": {
        "model": "gemini-2.0-flash",
        "base_url": "https://generativelanguage.googleapis.com/v1beta",
        "env_key": "GOOGLE_API_KEY",
    },
}


def _select_provider(task_type: str = "chat",
                     preferred: str = "") -> str | None:
    """Select best available provider for the task."""
    if preferred and preferred in PROVIDER_MODELS:
        cfg = PROVIDER_MODELS[preferred]
        if has_env(cfg["env_key"]):
            return preferred

    # Task-based routing
    if task_type in {"security_review", "vulnerability_analysis"}:
        if has_env("HF_TOKEN"):
            return "whiterabbitneo"
    if task_type in {"code_review", "repo_analysis"}:
        if has_env("HF_TOKEN"):
            return "deepseek_hf"
        if has_env("OPENROUTER_API_KEY"):
            return "deepseek_openrouter"
    # Default: Kimi
    if kimi_source() == "moonshot" and has_env("KIMI_API_KEY"):
        return "kimi_moonshot"
    if has_env("HF_TOKEN"):
        return "kimi_hf"
    if has_env("GOOGLE_API_KEY"):
        return "gemini"
    if has_env("OPENROUTER_API_KEY"):
        return "deepseek_openrouter"
    return None


def _call_openai_compat(provider: str, messages: list[dict[str, str]],
                        timeout: int = 30) -> dict[str, Any]:
    """Call an OpenAI-compatible API (HF Router, OpenRouter, Moonshot)."""
    cfg = PROVIDER_MODELS[provider]
    api_key = os.environ.get(cfg["env_key"], "")
    model = env_str(f"{provider.upper()}_MODEL", cfg["model"])
    base_url = env_str(f"{provider.upper()}_BASE_URL", cfg["base_url"])

    url = f"{base_url}/chat/completions"
    payload = json.dumps({
        "model": model, "messages": messages,
        "max_tokens": 4096, "temperature": 0.7,
    }).encode()

    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {api_key}",
    }
    req = Request(url, data=payload, headers=headers, method="POST")
    ctx = ssl.create_default_context()
    with urlopen(req, timeout=timeout, context=ctx) as resp:
        return json.loads(resp.read().decode())


def _call_gemini(messages: list[dict[str, str]],
                 timeout: int = 30) -> dict[str, Any]:
    """Call Gemini API."""
    api_key = os.environ.get("GOOGLE_API_KEY", "")
    model = env_str("GEMINI_MODEL", "gemini-2.0-flash")
    url = (f"https://generativelanguage.googleapis.com/v1beta/"
           f"models/{model}:generateContent?key={api_key}")

    contents = [{"parts": [{"text": m["content"]}],
                 "role": "user" if m["role"] == "user" else "model"}
                for m in messages]
    payload = json.dumps({"contents": contents}).encode()
    req = Request(url, data=payload,
                  headers={"Content-Type": "application/json"}, method="POST")
    ctx = ssl.create_default_context()
    with urlopen(req, timeout=timeout, context=ctx) as resp:
        return json.loads(resp.read().decode())


def execute(*, action: str, prompt: str = "",
            messages: list[dict[str, str]] | None = None,
            scope: str = "general", task_type: str = "chat",
            model: str = "", caller: str = "", channel: str = "",
            session: str = "") -> dict[str, Any]:
    action = action.strip().lower()

    if action not in APPROVED_ACTIONS:
        return {"ok": False, "tool": "sara.llm_router",
                "error": f"action not approved: {action}"}

    # Non-network actions
    if action == "provider_status":
        return {"ok": True, "tool": "sara.llm_router",
                "providers": provider_availability(),
                "kimi_source": kimi_source(),
                "gemini_backend": gemini_backend()}

    if action == "list_models":
        available = {}
        for name, cfg in PROVIDER_MODELS.items():
            available[name] = {
                "model": cfg["model"],
                "available": has_env(cfg["env_key"]),
            }
        return {"ok": True, "tool": "sara.llm_router", "models": available}

    if action == "summary":
        return {"ok": True, "tool": "sara.llm_router",
                "summary": {
                    "total_providers": len(PROVIDER_MODELS),
                    "available": sum(1 for c in PROVIDER_MODELS.values()
                                     if has_env(c["env_key"])),
                    "scope_policy": {k: sorted(v) for k, v in SCOPE_POLICY.items()},
                }}

    # Network actions - validate scope
    allowed_actions = set()
    for s in scope.split(","):
        allowed_actions.update(SCOPE_POLICY.get(s.strip(), set()))
    allowed_actions.update(SCOPE_POLICY.get("general", set()))

    if action not in allowed_actions and action != "chat":
        aid = audit.record_denial(
            tool="sara.llm_router",
            reason=f"action '{action}' not allowed in scope '{scope}'",
            caller=caller, channel=channel,
        )
        return {"ok": False, "tool": "sara.llm_router",
                "error": f"action not allowed in scope: {scope}",
                "audit_id": aid}

    provider = _select_provider(task_type, model)
    if provider is None:
        return {"ok": False, "tool": "sara.llm_router",
                "error": "no LLM provider configured (set HF_TOKEN, GOOGLE_API_KEY, etc.)"}

    if messages is None:
        if prompt:
            messages = [{"role": "user", "content": prompt}]
        else:
            return {"ok": False, "tool": "sara.llm_router",
                    "error": "prompt or messages required"}

    aid = audit.record_event(
        event_type="llm_route", tool="sara.llm_router",
        caller=caller, channel=channel, decision="allowed",
        metadata={"action": action, "provider": provider, "scope": scope},
    )

    timeout = llm_default_timeout()
    try:
        if provider == "gemini":
            raw = _call_gemini(messages, timeout)
            text = raw.get("candidates", [{}])[0].get("content", {}).get(
                "parts", [{}])[0].get("text", "")
        else:
            raw = _call_openai_compat(provider, messages, timeout)
            text = raw.get("choices", [{}])[0].get("message", {}).get("content", "")

        return {"ok": True, "tool": "sara.llm_router",
                "provider": provider,
                "model": PROVIDER_MODELS[provider]["model"],
                "response": text, "audit_id": aid}

    except (HTTPError, URLError, OSError, json.JSONDecodeError) as exc:
        return {"ok": False, "tool": "sara.llm_router",
                "provider": provider, "error": str(exc),
                "audit_id": aid}
