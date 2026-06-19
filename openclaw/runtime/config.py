"""Runtime configuration loader for OpenClaw.

Loads openclaw.json and merges environment variable overrides.
Never logs or exposes secret values.
"""

from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any


OPENCLAW_ROOT = Path(__file__).resolve().parents[1]
CONFIG_PATH = OPENCLAW_ROOT / "openclaw.json"

_cached_config: dict[str, Any] | None = None


def _load_raw() -> dict[str, Any]:
    if not CONFIG_PATH.is_file():
        return {}
    return json.loads(CONFIG_PATH.read_text(encoding="utf-8"))


def load_config(*, force_reload: bool = False) -> dict[str, Any]:
    """Load and cache the openclaw.json configuration."""
    global _cached_config
    if _cached_config is not None and not force_reload:
        return dict(_cached_config)
    _cached_config = _load_raw()
    return dict(_cached_config)


def gateway_config() -> dict[str, Any]:
    return dict(load_config().get("gateway", {}))


def agent_config(agent_id: str = "sara") -> dict[str, Any]:
    agents = load_config().get("agents", {})
    for agent in agents.get("list", []):
        if agent.get("id") == agent_id:
            return dict(agent)
    return dict(agents.get("defaults", {}))


def tools_config() -> dict[str, Any]:
    return dict(load_config().get("tools", {}))


def skills_config() -> dict[str, Any]:
    return dict(load_config().get("skills", {}))


def channels_config() -> dict[str, Any]:
    return dict(load_config().get("channels", {}))


def security_config() -> dict[str, Any]:
    return dict(load_config().get("security", {}))


def mcp_config() -> dict[str, Any]:
    return dict(load_config().get("mcp", {}))


def allowed_tools() -> list[str]:
    cfg = tools_config()
    return list(cfg.get("allow", []))


def denied_tools() -> list[str]:
    cfg = tools_config()
    return list(cfg.get("deny", []))


# --- Environment-based overrides (never expose secrets) ---

def env_str(key: str, default: str = "") -> str:
    return os.environ.get(key, default)


def env_bool(key: str, default: bool = False) -> bool:
    value = os.environ.get(key, "").strip().lower()
    if not value:
        return default
    return value in {"1", "true", "yes", "on"}


def env_int(key: str, default: int = 0) -> int:
    value = os.environ.get(key, "").strip()
    if not value:
        return default
    try:
        return int(value)
    except ValueError:
        return default


def has_env(key: str) -> bool:
    """Check if an environment variable is set without revealing its value."""
    return key in os.environ and bool(os.environ[key].strip())


def audit_log_path() -> Path:
    return Path(env_str("SARA_AUDIT_LOG", str(OPENCLAW_ROOT / "logs" / "sara_audit.jsonl")))


def reports_dir() -> Path:
    return Path(env_str("SARA_REPORTS_DIR", str(OPENCLAW_ROOT / "reports")))


def admin_review_mode() -> bool:
    return env_bool("SARA_ADMIN_REVIEW_MODE", False)


def llm_default_timeout() -> int:
    return env_int("SARA_LLM_DEFAULT_TIMEOUT", 30)


def llm_max_retries() -> int:
    return env_int("SARA_LLM_MAX_RETRIES", 2)


# --- Provider availability (check without exposing keys) ---

def provider_availability() -> dict[str, bool]:
    """Return which LLM providers have credentials configured."""
    return {
        "huggingface": has_env("HF_TOKEN"),
        "kimi_moonshot": has_env("KIMI_API_KEY"),
        "openrouter": has_env("OPENROUTER_API_KEY"),
        "google_ai_studio": has_env("GOOGLE_API_KEY"),
        "google_vertex": has_env("GOOGLE_APPLICATION_CREDENTIALS"),
        "virustotal": has_env("VT_API_KEY"),
        "abuseipdb": has_env("ABUSEIPDB_API_KEY"),
        "otx": has_env("OTX_API_KEY"),
        "shodan": has_env("SHODAN_API_KEY"),
    }


def kimi_source() -> str:
    return env_str("KIMI_SOURCE", "hf")


def gemini_backend() -> str:
    return env_str("GEMINI_BACKEND", "auto")
