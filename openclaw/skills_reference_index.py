"""Read-only skills inventory index for OpenClaw repository references."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from openclaw.reference_sources_loader import _matches, _read_json


@dataclass(frozen=True)
class SkillReference:
    skill_id: str
    skill_name: str
    source_repo: str
    relative_path: str
    category: str
    mode: str
    safety_level: str
    runtime_candidate: bool
    execution_allowed: bool
    requires_approval: bool
    allowed_scope: list[str]
    blocked_scope: list[str]
    notes: str


def load_skills() -> list[SkillReference]:
    data = _read_json("skills_inventory.json")
    return [SkillReference(**item) for item in data.get("skills", [])]


def find_skill(query: str) -> list[SkillReference]:
    return [
        skill
        for skill in load_skills()
        if _matches(
            query,
            skill.skill_name,
            skill.skill_id,
            skill.source_repo,
            skill.relative_path,
            skill.category,
            skill.mode,
            skill.safety_level,
            skill.notes,
        )
    ]


def skills_summary() -> dict[str, Any]:
    data = _read_json("skills_inventory.json")
    return dict(data.get("summary", {}))
