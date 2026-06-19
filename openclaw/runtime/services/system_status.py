"""sara.system_status - Runtime health and status reporting."""

from __future__ import annotations

import os
import platform
import time
from datetime import datetime, timezone
from typing import Any

from openclaw.runtime import audit
from openclaw.runtime.config import load_config, provider_availability


_START_TIME = time.monotonic()


def execute(*, include_metrics: bool = False, caller: str = "",
            channel: str = "", session: str = "") -> dict[str, Any]:
    aid = audit.record_tool_call(
        tool="sara.system_status", caller=caller, channel=channel,
        session=session, decision="allowed", risk_level="low",
    )
    status: dict[str, Any] = {
        "agent": "Sara",
        "runtime": "OpenClaw",
        "version": "1.0.0",
        "status": "operational",
        "uptime_seconds": round(time.monotonic() - _START_TIME, 1),
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "platform": platform.system(),
        "python_version": platform.python_version(),
    }

    if include_metrics:
        status["providers"] = provider_availability()
        status["pid"] = os.getpid()
        config = load_config()
        status["tools_allowed"] = len(config.get("tools", {}).get("allow", []))
        status["tools_denied"] = len(config.get("tools", {}).get("deny", []))
        status["channels"] = {
            name: {"enabled": ch.get("enabled", False)}
            for name, ch in config.get("channels", {}).items()
        }
        recent = audit.recent_events(10)
        status["recent_audit_count"] = len(recent)

    return {"ok": True, "tool": "sara.system_status", "status": status,
            "audit_id": aid}
