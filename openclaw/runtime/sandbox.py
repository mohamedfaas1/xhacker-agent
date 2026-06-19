"""Sandbox enforcement for OpenClaw/Sara.

Ensures non-main sessions operate within restricted sandbox scope.
"""

from __future__ import annotations

from typing import Any

from openclaw.runtime.config import agent_config


SANDBOX_MODES = {"non-main", "always", "off"}


def get_sandbox_config(agent_id: str = "sara") -> dict[str, Any]:
    cfg = agent_config(agent_id)
    return dict(cfg.get("sandbox", {"mode": "non-main", "workspaceAccess": "ro", "scope": "session"}))


def is_sandboxed(*, session: str = "", agent_id: str = "sara") -> bool:
    sandbox = get_sandbox_config(agent_id)
    mode = sandbox.get("mode", "non-main")
    if mode == "always":
        return True
    if mode == "off":
        return False
    return session != "main" and bool(session)


def enforce_sandbox(*, session: str = "", agent_id: str = "sara",
                    action: str = "") -> dict[str, Any]:
    sandboxed = is_sandboxed(session=session, agent_id=agent_id)
    config = get_sandbox_config(agent_id)

    if sandboxed and config.get("workspaceAccess") == "ro":
        write_actions = {"write", "delete", "modify", "create", "execute"}
        if action.lower() in write_actions:
            return {"allowed": False, "sandboxed": True,
                    "reason": "sandbox_read_only_workspace"}

    return {"allowed": True, "sandboxed": sandboxed,
            "workspace_access": config.get("workspaceAccess", "ro")}
