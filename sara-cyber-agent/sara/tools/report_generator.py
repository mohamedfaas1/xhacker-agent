"""Report generator — placeholder."""

from __future__ import annotations

from typing import Any, Dict


class ReportGeneratorTool:
    name = "report_generator"
    description = "Report generator placeholder."

    async def run(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        data = inputs.get("data", {})
        return {
            "ok": True,
            "tool": self.name,
            "data": data,
            "message": "Report generator placeholder. Implement Markdown/PDF generation later.",
        }
