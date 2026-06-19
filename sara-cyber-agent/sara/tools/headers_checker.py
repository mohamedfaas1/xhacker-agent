"""HTTP security headers checker — placeholder."""

from __future__ import annotations

from typing import Any, Dict


class HeadersCheckerTool:
    name = "headers_checker"
    description = "HTTP security headers checker placeholder."

    async def run(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        domain = inputs.get("domain")
        return {
            "ok": True,
            "tool": self.name,
            "domain": domain,
            "message": "Headers checker placeholder. Implement real HTTP header checks later.",
            "expected_headers": [
                "Content-Security-Policy",
                "Strict-Transport-Security",
                "X-Frame-Options",
                "X-Content-Type-Options",
                "Referrer-Policy",
                "Permissions-Policy",
            ],
        }
