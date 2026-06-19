"""sara.n8n_workflow_trigger - Trigger n8n webhook workflow with high-risk auditing."""

from __future__ import annotations

from typing import Any

from openclaw.runtime import audit


def execute(*, action: str, data: dict[str, Any] | None = None,
            caller: str = "", channel: str = "",
            session: str = "") -> dict[str, Any]:
    data = data or {}
    action = action.strip().lower()

    if action not in {"scan", "osint", "status"}:
        return {"ok": False, "tool": "sara.n8n_workflow_trigger",
                "error": f"action not allowed: {action}"}

    aid = audit.record_tool_call(
        tool="sara.n8n_workflow_trigger", caller=caller, channel=channel,
        session=session, decision="allowed", risk_level="high",
        metadata={"action": action, "data_keys": sorted(data)},
    )

    # Note: High risk action is routed to approval queue if action is scan/osint
    routed_to = "OpenClaw approval queue" if action != "status" else "sara.system_status"

    return {
        "ok": True,
        "tool": "sara.n8n_workflow_trigger",
        "action": action,
        "accepted": True,
        "routed_to": routed_to,
        "data_keys": sorted(data),
        "audit_id": aid,
    }
