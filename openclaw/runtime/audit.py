"""Structured JSONL audit event logging for OpenClaw/Sara.

Every tool invocation and permission decision produces an audit event.
Events are append-only JSONL. Never logs secret values or credentials.
"""

from __future__ import annotations

import hashlib
import json
import os
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

_LOG_PATH: Path | None = None


def _get_log_path() -> Path:
    global _LOG_PATH
    if _LOG_PATH is not None:
        return _LOG_PATH
    from openclaw.runtime.config import audit_log_path
    _LOG_PATH = audit_log_path()
    _LOG_PATH.parent.mkdir(parents=True, exist_ok=True)
    return _LOG_PATH


def _audit_id() -> str:
    return f"aud_{uuid.uuid4().hex[:16]}"


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


def hash_value(value: str) -> str:
    return hashlib.sha256(value.encode()).hexdigest()[:16]


def record_event(*, event_type: str, tool: str = "", caller: str = "",
                 channel: str = "", session: str = "", decision: str = "",
                 reason: str = "", risk_level: str = "low",
                 metadata: dict[str, Any] | None = None) -> str:
    aid = _audit_id()
    event: dict[str, Any] = {
        "audit_id": aid, "timestamp": _now(), "event_type": event_type,
        "tool": tool, "caller": caller, "channel": channel,
        "session": session, "decision": decision, "reason": reason,
        "risk_level": risk_level, "pid": os.getpid(),
    }
    if metadata:
        safe = {k: v for k, v in metadata.items()
                if not any(s in k.lower() for s in ("key", "token", "secret", "password"))}
        event["metadata"] = safe
    try:
        with _get_log_path().open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(event, default=str) + "\n")
    except OSError:
        pass
    return aid


def record_tool_call(*, tool: str, caller: str = "", channel: str = "",
                     session: str = "", decision: str = "allowed",
                     reason: str = "", risk_level: str = "low",
                     metadata: dict[str, Any] | None = None) -> str:
    return record_event(event_type="tool_call", tool=tool, caller=caller,
                        channel=channel, session=session, decision=decision,
                        reason=reason, risk_level=risk_level, metadata=metadata)


def record_denial(*, tool: str, reason: str, caller: str = "",
                  channel: str = "", risk_level: str = "high") -> str:
    return record_event(event_type="access_denied", tool=tool, caller=caller,
                        channel=channel, decision="denied", reason=reason,
                        risk_level=risk_level)


def recent_events(limit: int = 50) -> list[dict[str, Any]]:
    path = _get_log_path()
    if not path.is_file():
        return []
    events: list[dict[str, Any]] = []
    try:
        for line in path.read_text(encoding="utf-8").splitlines():
            if line.strip():
                try:
                    events.append(json.loads(line))
                except json.JSONDecodeError:
                    continue
    except OSError:
        return []
    return events[-limit:]
