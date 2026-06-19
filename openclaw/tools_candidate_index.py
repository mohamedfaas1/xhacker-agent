"""Read-only OpenClaw tool candidate index.

Tool candidates are suggestions for future wrappers only. This module never
executes candidate tools or installs their dependencies.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from openclaw.reference_sources_loader import _matches, _read_json


@dataclass(frozen=True)
class ToolCandidate:
    tool_id: str
    tool_name: str
    source_repo: str
    relative_path: str
    language: str
    purpose: str
    mode: str
    runtime_candidate: bool
    requires_dependency_install: bool
    dependency_install_requires_approval: bool
    execution_allowed: bool
    execution_policy: str
    allowed_targets: list[str]
    blocked_targets: list[str]


def load_tool_candidates() -> list[ToolCandidate]:
    data = _read_json("tools_inventory.json")
    return [ToolCandidate(**item) for item in data.get("tools", [])]


def find_tool_candidate(query: str) -> list[ToolCandidate]:
    return [
        tool
        for tool in load_tool_candidates()
        if _matches(
            query,
            tool.tool_name,
            tool.tool_id,
            tool.source_repo,
            tool.relative_path,
            tool.language,
            tool.purpose,
            tool.mode,
        )
    ]


def tools_summary() -> dict[str, Any]:
    tools = load_tool_candidates()
    return {
        "total": len(tools),
        "by_mode": {
            mode: sum(1 for item in tools if item.mode == mode)
            for mode in sorted({item.mode for item in tools})
        },
        "execution_allowed": sum(1 for item in tools if item.execution_allowed),
    }
