"""Task executor — placeholder for tool-chain execution."""

from __future__ import annotations

from typing import Any, Dict


class TaskExecutor:
    async def execute(self, plan: Dict[str, Any]) -> Dict[str, Any]:
        return {
            "ok": True,
            "plan": plan,
            "message": (
                "Executor placeholder. "
                "Tool execution will be implemented through the tools registry."
            ),
        }
