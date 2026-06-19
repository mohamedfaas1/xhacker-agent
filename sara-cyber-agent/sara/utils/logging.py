"""Audit logging — redacts secrets before writing to JSONL."""

from __future__ import annotations

import json
import os
import time
from typing import Any, Dict

from sara.utils.settings import get_settings

_SECRET_KEYS = frozenset(
    {
        "hf_token", "gemini_api_key", "external_guard_api_key",
        "HF_TOKEN", "GEMINI_API_KEY", "EXTERNAL_GUARD_API_KEY",
        "authorization", "api_key", "token", "password", "secret",
    }
)


def redact_secrets(data: Dict[str, Any]) -> Dict[str, Any]:
    """Recursively replace secret values with ***REDACTED***."""
    result: Dict[str, Any] = {}
    for key, value in data.items():
        if key.lower() in {k.lower() for k in _SECRET_KEYS}:
            result[key] = "***REDACTED***"
        elif isinstance(value, dict):
            result[key] = redact_secrets(value)
        else:
            result[key] = value
    return result


def write_audit_event(event_type: str, payload: Dict[str, Any]) -> None:
    """Write a single JSONL audit event to the configured log path."""
    settings = get_settings()
    log_path = settings.audit_log_path
    os.makedirs(os.path.dirname(os.path.abspath(log_path)), exist_ok=True)

    event = {
        "ts": time.time(),
        "event_type": event_type,
        "payload": redact_secrets(payload),
    }
    with open(log_path, "a", encoding="utf-8") as fh:
        fh.write(json.dumps(event, ensure_ascii=False) + "\n")
