"""Read-only OpenClaw repository/reference catalog loader.

This module intentionally reads only OpenClaw custody JSON. It does not import
or execute code from any Git submodule.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass
import json
from pathlib import Path
from typing import Any


OPENCLAW_ROOT = Path(__file__).resolve().parent
CUSTODY_ROOT = OPENCLAW_ROOT / "custody"


@dataclass(frozen=True)
class ReferenceSource:
    source_id: str
    name: str
    path: str
    source_kind: str
    risk_level: str
    reference_only_default: bool
    allowed_uses: list[str]
    blocked_uses: list[str]


def _read_json(filename: str) -> dict[str, Any]:
    path = CUSTODY_ROOT / filename
    if not path.is_file():
        return {}
    return json.loads(path.read_text(encoding="utf-8"))


def _matches(query: str, *values: object) -> bool:
    needle = query.strip().lower()
    if not needle:
        return True
    return any(needle in str(value).lower() for value in values)


def load_reference_sources() -> list[ReferenceSource]:
    data = _read_json("reference_sources.json")
    return [ReferenceSource(**item) for item in data.get("sources", [])]


def find_reference_source(query: str) -> list[ReferenceSource]:
    return [
        source
        for source in load_reference_sources()
        if _matches(query, source.name, source.path, source.source_kind, source.risk_level)
    ]


def load_submodules() -> list[dict[str, Any]]:
    return list(_read_json("submodules_manifest.json").get("repositories", []))


def load_risk_policy() -> list[dict[str, Any]]:
    return list(_read_json("repo_risk_policy.json").get("repositories", []))


def catalog_summary() -> dict[str, Any]:
    submodules = load_submodules()
    sources = load_reference_sources()
    risks = load_risk_policy()
    return {
        "submodule_count": len(submodules),
        "reference_source_count": len(sources),
        "risk_counts": {
            level: sum(1 for item in risks if item.get("risk_level") == level)
            for level in sorted({str(item.get("risk_level", "UNKNOWN")) for item in risks})
        },
        "reference_only_default": True,
        "execution_allowed_default": False,
    }


def as_dicts(items: list[Any]) -> list[dict[str, Any]]:
    return [asdict(item) if hasattr(item, "__dataclass_fields__") else dict(item) for item in items]
