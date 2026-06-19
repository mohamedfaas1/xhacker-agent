"""sara.lab_tool_execute - Execute approved lab-only tool wrappers."""

from __future__ import annotations

from typing import Any

from openclaw.lab_tool_executor import execute_approved_lab_tool
from openclaw.runtime import audit
from openclaw.runtime.intent_classifier import resolve_lab_alias


def execute(*, tool_id: str = "", alias: str = "", message: str = "",
            scope: str, target: str = "localhost", args: list[str] | None = None,
            lab_confirmed: bool = False, authorization_note: str = "",
            caller: str = "", channel: str = "", session: str = "") -> dict[str, Any]:
    args = args or []

    # Resolve tool_id
    resolved_id = tool_id.strip()
    if not resolved_id:
        # Try resolving from alias or message
        for val in (alias, message):
            if val:
                # Resolve via intent/alias mapping
                res = resolve_lab_alias(val.strip())
                if res:
                    resolved_id = res
                    break
        if not resolved_id:
            resolved_id = alias.strip() or message.strip()

    if not resolved_id:
        return {"ok": False, "tool": "sara.lab_tool_execute",
                "error": "tool_id, alias, or message is required"}

    if not lab_confirmed:
        return {"ok": False, "tool": "sara.lab_tool_execute",
                "error": "lab_confirmed=true is required for lab execution"}

    if len(authorization_note.strip()) < 8:
        return {"ok": False, "tool": "sara.lab_tool_execute",
                "error": "authorization_note must explain the lab authorization"}

    aid = audit.record_tool_call(
        tool="sara.lab_tool_execute", caller=caller, channel=channel,
        session=session, decision="executing", risk_level="high",
        metadata={
            "tool_id": resolved_id,
            "scope": scope,
            "target": target,
            "args_count": len(args),
            "authorization_note": authorization_note,
        },
    )

    try:
        res = execute_approved_lab_tool(
            tool_id=resolved_id,
            scope=scope,
            target=target,
            args=args,
            lab_confirmed=lab_confirmed,
            authorization_note=authorization_note,
        )
        # Update audit log to show success
        audit.record_event(
            event_type="lab_tool_execution_success",
            tool="sara.lab_tool_execute", caller=caller, channel=channel,
            decision="allowed",
            metadata={"tool_id": resolved_id, "returncode": res.get("returncode")},
        )
        return {"ok": True, "tool": "sara.lab_tool_execute", "result": res, "audit_id": aid}
    except Exception as exc:
        audit.record_denial(
            tool="sara.lab_tool_execute",
            reason=f"execution_error: {exc}",
            caller=caller, channel=channel,
        )
        return {"ok": False, "tool": "sara.lab_tool_execute", "error": str(exc), "audit_id": aid}
