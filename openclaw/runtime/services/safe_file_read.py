"""sara.safe_file_read - Scoped project file reader with path validation."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from openclaw.runtime import audit
from openclaw.runtime.config import OPENCLAW_ROOT

import yaml

SECURITY_DIR = OPENCLAW_ROOT / "security"
POLICY_FILE = SECURITY_DIR / "filesystem_policy.yaml"

_policy: dict[str, Any] | None = None


def _load_policy() -> dict[str, Any]:
    global _policy
    if _policy is not None:
        return _policy
    if POLICY_FILE.is_file():
        _policy = yaml.safe_load(POLICY_FILE.read_text(encoding="utf-8")) or {}
    else:
        _policy = {}
    return _policy


def _expand(path_str: str) -> str:
    return str(Path(path_str).expanduser())


def _is_blocked(resolved: Path) -> bool:
    policy = _load_policy()
    blocked = policy.get("blocked_paths", [])
    resolved_str = str(resolved)
    for bp in blocked:
        expanded = _expand(bp)
        if resolved_str.startswith(expanded):
            return True
    return False


def _is_allowed_read(resolved: Path) -> bool:
    policy = _load_policy()
    allowed = policy.get("allowed_read_paths", [])
    if not allowed:
        return True
    workspace = OPENCLAW_ROOT.parent
    resolved_str = str(resolved)
    for ap in allowed:
        full = str((workspace / ap).resolve())
        if resolved_str.startswith(full):
            return True
    return False


def execute(*, path: str, max_bytes: int = 20000, caller: str = "",
            channel: str = "", session: str = "") -> dict[str, Any]:
    max_bytes = min(max(max_bytes, 100), 100000)

    workspace = OPENCLAW_ROOT.parent
    resolved = (workspace / path).resolve()

    if _is_blocked(resolved):
        aid = audit.record_denial(
            tool="sara.safe_file_read", reason="blocked_path",
            caller=caller, channel=channel,
        )
        return {"ok": False, "tool": "sara.safe_file_read",
                "error": "path is blocked by security policy", "audit_id": aid}

    if not _is_allowed_read(resolved):
        aid = audit.record_denial(
            tool="sara.safe_file_read", reason="path_not_in_allowed_list",
            caller=caller, channel=channel,
        )
        return {"ok": False, "tool": "sara.safe_file_read",
                "error": "path is not in allowed read paths", "audit_id": aid}

    if not resolved.is_file():
        aid = audit.record_tool_call(
            tool="sara.safe_file_read", caller=caller, channel=channel,
            session=session, decision="file_not_found", risk_level="medium",
        )
        return {"ok": False, "tool": "sara.safe_file_read",
                "error": "file not found", "audit_id": aid}

    try:
        raw = resolved.read_bytes()[:max_bytes]
        content = raw.decode("utf-8", errors="replace")
        truncated = resolved.stat().st_size > max_bytes
    except OSError as exc:
        aid = audit.record_denial(
            tool="sara.safe_file_read", reason=f"read_error: {exc}",
            caller=caller, channel=channel,
        )
        return {"ok": False, "tool": "sara.safe_file_read",
                "error": str(exc), "audit_id": aid}

    aid = audit.record_tool_call(
        tool="sara.safe_file_read", caller=caller, channel=channel,
        session=session, decision="allowed", risk_level="medium",
        metadata={"path": path, "bytes_read": len(raw), "truncated": truncated},
    )
    return {"ok": True, "tool": "sara.safe_file_read", "path": path,
            "content": content, "truncated": truncated, "audit_id": aid}
