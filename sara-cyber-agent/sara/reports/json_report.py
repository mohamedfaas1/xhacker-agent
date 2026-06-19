"""JSON report generator."""

from __future__ import annotations

from typing import Any, Dict


def generate_json_report(data: Dict[str, Any]) -> Dict[str, Any]:
    return {"ok": True, "report": data}
