"""Runtime candidate registry with deny-by-default execution decisions."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from openclaw.reference_sources_loader import _matches, _read_json


APPROVED_SCOPES = {
    "local_lab",
    "localhost",
    "owned_assets",
    "authorized_scope",
    "ctf",
    "authorized_bug_bounty",
    "internal_assessment",
}


@dataclass(frozen=True)
class RuntimeCandidate:
    candidate_id: str
    source_repo: str
    path: str
    name: str
    purpose: str
    category: str
    required_review: list[str]
    default_execution_allowed: bool
    allowed_after_approval: bool
    allowed_scope: list[str]


def load_runtime_candidates() -> list[RuntimeCandidate]:
    data = _read_json("runtime_candidates.json")
    return [RuntimeCandidate(**item) for item in data.get("candidates", [])]


def find_runtime_candidate(query: str) -> list[RuntimeCandidate]:
    return [
        candidate
        for candidate in load_runtime_candidates()
        if _matches(query, candidate.candidate_id, candidate.name, candidate.path, candidate.purpose)
    ]


def approved_lab_tools() -> set[str]:
    data = _read_json("approved_lab_tools.json")
    return {str(item.get("tool_id", item)) for item in data.get("approved_tools", [])}


def load_approved_lab_tools() -> list[dict[str, Any]]:
    data = _read_json("approved_lab_tools.json")
    tools: list[dict[str, Any]] = []
    for item in data.get("approved_tools", []):
        if isinstance(item, str):
            tools.append({"tool_id": item, "runner": "metadata_only", "execution_allowed": False})
        elif isinstance(item, dict):
            tools.append(dict(item))
    return tools


def load_approved_lab_tool(tool_id: str) -> dict[str, Any] | None:
    data = _read_json("approved_lab_tools.json")
    for item in data.get("approved_tools", []):
        if isinstance(item, str) and item == tool_id:
            return {"tool_id": item, "runner": "metadata_only"}
        if isinstance(item, dict) and str(item.get("tool_id", "")) == tool_id:
            return dict(item)
    return None


def is_execution_allowed(tool_id: str, scope: str) -> bool:
    if scope not in APPROVED_SCOPES:
        return False
    return tool_id in approved_lab_tools()


def execution_decision(tool_id: str, scope: str) -> dict[str, Any]:
    allowed = is_execution_allowed(tool_id, scope)
    return {
        "tool_id": tool_id,
        "scope": scope,
        "execution_allowed": allowed,
        "reason": "approved_lab_tool_in_authorized_scope" if allowed else "deny_by_default_reference_only",
    }
