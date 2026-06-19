"""Dependency vulnerability scanner — placeholder."""

from __future__ import annotations

from typing import Any, Dict


class DependencyScannerTool:
    name = "dependency_scanner"
    description = "Dependency vulnerability scanner placeholder."

    async def run(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        path = inputs.get("path")
        return {
            "ok": True,
            "tool": self.name,
            "path": path,
            "message": (
                "Dependency scanner placeholder. "
                "Integrate pip-audit, npm audit, OSV, or Trivy later."
            ),
        }
