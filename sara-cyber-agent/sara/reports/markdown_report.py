"""Markdown report generator."""

from __future__ import annotations

from typing import Any, Dict


def generate_markdown_report(title: str, data: Dict[str, Any]) -> str:
    import json

    lines = [
        f"# {title}",
        "",
        "## Data",
        "",
        "```json",
        json.dumps(data, indent=2, ensure_ascii=False),
        "```",
    ]
    return "\n".join(lines)
