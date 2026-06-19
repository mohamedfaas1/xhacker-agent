"""Task planner — placeholder for multi-step planning."""

from __future__ import annotations

from typing import Any, Dict


class TaskPlanner:
    async def plan(self, user_text: str, task_type: str) -> Dict[str, Any]:
        return {
            "task_type": task_type,
            "steps": [
                "receive_input",
                "external_guard_check",
                "route_to_model",
                "generate_response",
                "return_result",
            ],
            "user_text": user_text,
        }
