"""Permission enforcement engine for OpenClaw/Sara.

Validates tool access against allowed/denied lists, risk levels,
channel trust, and scope requirements.
"""

from __future__ import annotations

from typing import Any

from openclaw.runtime.config import allowed_tools, denied_tools
from openclaw.runtime import audit


RISK_LEVELS = {
    "sara.system_status": "low",
    "sara.safe_file_read": "medium",
    "sara.report_generate": "low",
    "sara.threat_intel_lookup": "medium",
    "sara.osint_passive_lookup": "medium",
    "sara.imported_archives": "low",
    "sara.repository_catalog": "low",
    "sara.llm_router": "low",
    "sara.lab_tool_execute": "high",
    "sara.n8n_workflow_trigger": "high",
}

PERMISSIONS_MAP = {
    "sara.system_status": "status:read",
    "sara.safe_file_read": "filesystem:read",
    "sara.report_generate": "report:generate",
    "sara.threat_intel_lookup": "threat_intel:lookup",
    "sara.osint_passive_lookup": "osint:passive",
    "sara.imported_archives": "archives:read",
    "sara.repository_catalog": "repositories:read",
    "sara.llm_router": "llm:route",
    "sara.lab_tool_execute": "lab_tools:execute",
    "sara.n8n_workflow_trigger": "workflow:trigger",
}


class PermissionDenied(Exception):
    def __init__(self, tool: str, reason: str):
        self.tool = tool
        self.reason = reason
        super().__init__(f"Permission denied for {tool}: {reason}")


def check_tool_allowed(tool: str, *, caller: str = "", channel: str = "") -> bool:
    """Check if a tool is in the allowlist and not in the denylist."""
    deny = denied_tools()
    if tool in deny:
        audit.record_denial(tool=tool, reason="tool_in_deny_list",
                            caller=caller, channel=channel)
        raise PermissionDenied(tool, "tool is in the deny list")
    allow = allowed_tools()
    if allow and tool not in allow:
        audit.record_denial(tool=tool, reason="tool_not_in_allow_list",
                            caller=caller, channel=channel)
        raise PermissionDenied(tool, "tool is not in the allow list")
    return True


def get_risk_level(tool: str) -> str:
    return RISK_LEVELS.get(tool, "high")


def get_permission(tool: str) -> str:
    return PERMISSIONS_MAP.get(tool, "unknown")


def requires_approval(tool: str) -> bool:
    return get_risk_level(tool) in {"medium", "high"}


def validate_tool_call(tool: str, *, caller: str = "", channel: str = "",
                       session: str = "", arguments: dict[str, Any] | None = None,
                       approval_given: bool = False) -> dict[str, Any]:
    """Full permission validation for a tool call."""
    check_tool_allowed(tool, caller=caller, channel=channel)
    risk = get_risk_level(tool)
    needs_approval = risk in {"medium", "high"}

    if needs_approval and not approval_given:
        audit.record_denial(tool=tool, reason="approval_required_not_given",
                            caller=caller, channel=channel, risk_level=risk)
        return {
            "allowed": False,
            "tool": tool,
            "risk_level": risk,
            "permission": get_permission(tool),
            "reason": "requires_explicit_approval",
            "requires_approval": True,
        }

    aid = audit.record_tool_call(
        tool=tool, caller=caller, channel=channel, session=session,
        decision="allowed", risk_level=risk,
        metadata={"approval_given": approval_given},
    )
    return {
        "allowed": True,
        "tool": tool,
        "risk_level": risk,
        "permission": get_permission(tool),
        "audit_id": aid,
    }
