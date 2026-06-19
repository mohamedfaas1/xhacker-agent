"""Code reviewer — placeholder."""

from __future__ import annotations

from typing import Any, Dict


class CodeReviewerTool:
    name = "code_reviewer"
    description = "Code review workflow placeholder."

    async def run(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        path = inputs.get("path")
        return {
            "ok": True,
            "tool": self.name,
            "path": path,
            "message": (
                "Code reviewer placeholder. "
                "Integrate Semgrep/Bandit and LLM review later."
            ),
        }
