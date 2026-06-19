"""Main gateway entry point for the OpenClaw Runtime.

Orchestrates channel trust, sandbox checks, permission enforcement,
intent classification, tool routing, and audit logging.
"""

from __future__ import annotations

from typing import Any

from openclaw.runtime import audit, channel_trust, permissions, sandbox
from openclaw.runtime.intent_classifier import classify
from openclaw.runtime.services import dispatch_tool


def handle_message(message: str, *, caller: str = "", channel: str = "",
                   session: str = "") -> dict[str, Any]:
    """Handle an incoming user message by classifying intent and routing."""
    # 1. Validate Channel Trust
    trust = channel_trust.validate_channel(channel, caller=caller, session=session)
    if not trust.get("trusted", False):
        return {
            "ok": False,
            "error": f"channel trust validation failed: {trust.get('reason')}",
            "decision": "blocked",
        }

    # 2. Enforce Sandbox Policy for the user action
    sb = sandbox.enforce_sandbox(session=session, action="read")
    if not sb.get("allowed", True):
        return {
            "ok": False,
            "error": f"sandbox policy violation: {sb.get('reason')}",
            "decision": "blocked",
        }

    # 3. Classify intent
    classification = classify(message)
    if not classification.requires_tool:
        # General response (doesn't require calling a tool)
        return {
            "ok": True,
            "requires_tool": False,
            "intent": classification.intent,
            "confidence": classification.confidence,
            "text": "General cybersecurity query processed without tool invocation.",
        }

    # 4. Check if tool requires approval
    tool = classification.tool
    args = classification.parameters
    args.update({"caller": caller, "channel": channel, "session": session})

    val = permissions.validate_tool_call(
        tool, caller=caller, channel=channel, session=session,
        arguments=args, approval_given=not classification.requires_approval
    )

    if not val.get("allowed", False):
        return {
            "ok": False,
            "requires_tool": True,
            "tool": tool,
            "intent": classification.intent,
            "requires_approval": True,
            "risk_level": val.get("risk_level"),
            "permission": val.get("permission"),
            "error": "Requires explicit approval from trusted channel.",
        }

    # 5. Execute tool
    res = dispatch_tool(tool, args)
    return {
        "ok": res.get("ok", False),
        "requires_tool": True,
        "tool": tool,
        "intent": classification.intent,
        "result": res,
    }


def handle_tool_call(tool: str, arguments: dict[str, Any], *, caller: str = "",
                     channel: str = "", session: str = "",
                     approval_given: bool = False) -> dict[str, Any]:
    """Handle an explicit tool invocation request."""
    # 1. Validate Channel Trust
    trust = channel_trust.validate_channel(channel, caller=caller, session=session)
    if not trust.get("trusted", False):
        return {
            "ok": False,
            "error": f"channel trust validation failed: {trust.get('reason')}",
            "decision": "blocked",
        }

    # 2. Enforce Sandbox Policy for the action (modify if write action)
    is_write = tool in {"sara.lab_tool_execute", "sara.n8n_workflow_trigger"}
    sb = sandbox.enforce_sandbox(session=session, action="write" if is_write else "read")
    if not sb.get("allowed", True):
        return {
            "ok": False,
            "error": f"sandbox policy violation: {sb.get('reason')}",
            "decision": "blocked",
        }

    # 3. Validate tool permission
    val = permissions.validate_tool_call(
        tool, caller=caller, channel=channel, session=session,
        arguments=arguments, approval_given=approval_given
    )

    if not val.get("allowed", False):
        return {
            "ok": False,
            "requires_approval": val.get("requires_approval", False),
            "risk_level": val.get("risk_level"),
            "permission": val.get("permission"),
            "error": "Requires explicit approval.",
        }

    # 4. Dispatch and Execute tool
    kwargs = dict(arguments)
    kwargs.update({"caller": caller, "channel": channel, "session": session})
    return dispatch_tool(tool, kwargs)
