"""Tool registry — lists and dispatches all registered tools."""

from __future__ import annotations

from typing import Any, Dict

from sara.tools.code_reviewer import CodeReviewerTool
from sara.tools.dependency_scanner import DependencyScannerTool
from sara.tools.headers_checker import HeadersCheckerTool
from sara.tools.log_analyzer import LogAnalyzerTool
from sara.tools.report_generator import ReportGeneratorTool
from sara.tools.tls_checker import TLSCheckerTool
from sara.utils.logging import write_audit_event


class ToolRegistry:
    def __init__(self) -> None:
        self.tools: Dict[str, Any] = {
            "headers_checker":    HeadersCheckerTool(),
            "tls_checker":        TLSCheckerTool(),
            "dependency_scanner": DependencyScannerTool(),
            "code_reviewer":      CodeReviewerTool(),
            "log_analyzer":       LogAnalyzerTool(),
            "report_generator":   ReportGeneratorTool(),
        }

    def list_tools(self) -> Dict[str, Any]:
        return {
            name: {"name": tool.name, "description": tool.description}
            for name, tool in self.tools.items()
        }

    async def run_tool(self, name: str, inputs: Dict[str, Any]) -> Dict[str, Any]:
        if name not in self.tools:
            write_audit_event("tool.run.failed", {"tool": name, "reason": "unknown tool"})
            return {"ok": False, "error": f"Unknown tool: {name}"}

        write_audit_event("tool.run.started", {"tool": name, "inputs": inputs})
        try:
            result = await self.tools[name].run(inputs)
            write_audit_event("tool.run.finished", {"tool": name, "ok": result.get("ok")})
            return result
        except Exception as exc:
            write_audit_event("tool.run.failed", {"tool": name, "error": str(exc)})
            return {"ok": False, "tool": name, "error": str(exc)}
