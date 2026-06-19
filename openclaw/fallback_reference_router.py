"""Fallback source routing for read-only OpenClaw repository references."""

from __future__ import annotations

from dataclasses import dataclass

from openclaw.reference_sources_loader import _matches, _read_json


@dataclass(frozen=True)
class FallbackSource:
    when: str
    use_sources: list[str]
    mode: str
    requires_approval: bool = False


def load_fallback_rules() -> list[FallbackSource]:
    data = _read_json("fallback_sources.json")
    return [FallbackSource(**item) for item in data.get("fallback_rules", [])]


def route_fallback(task_type: str) -> list[FallbackSource]:
    return [
        rule
        for rule in load_fallback_rules()
        if _matches(task_type, rule.when, rule.mode, " ".join(rule.use_sources))
    ]
