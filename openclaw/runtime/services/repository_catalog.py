"""sara.repository_catalog - Read-only repository and skill catalog."""

from __future__ import annotations

from typing import Any

from openclaw.runtime import audit
from openclaw.reference_sources_loader import (
    catalog_summary, find_reference_source, load_submodules,
    load_risk_policy, as_dicts,
)
from openclaw.skills_reference_index import find_skill, skills_summary
from openclaw.tools_candidate_index import find_tool_candidate, tools_summary
from openclaw.runtime_candidate_registry import (
    find_runtime_candidate, load_approved_lab_tools,
)
from openclaw.fallback_reference_router import route_fallback


def execute(*, action: str, query: str = "", limit: int = 20,
            caller: str = "", channel: str = "",
            session: str = "") -> dict[str, Any]:
    action = action.strip().lower()
    limit = min(max(limit, 1), 100)

    aid = audit.record_tool_call(
        tool="sara.repository_catalog", caller=caller, channel=channel,
        session=session, decision="allowed", risk_level="low",
        metadata={"action": action, "query": query},
    )

    if action == "summary":
        return {"ok": True, "tool": "sara.repository_catalog",
                "catalog": catalog_summary(),
                "skills": skills_summary(),
                "tools": tools_summary(), "audit_id": aid}

    if action == "search_sources":
        sources = find_reference_source(query)
        return {"ok": True, "tool": "sara.repository_catalog",
                "results": as_dicts(sources[:limit]), "audit_id": aid}

    if action == "search_skills":
        skills = find_skill(query)
        return {"ok": True, "tool": "sara.repository_catalog",
                "results": as_dicts(skills[:limit]), "audit_id": aid}

    if action == "search_tools":
        tools = find_tool_candidate(query)
        return {"ok": True, "tool": "sara.repository_catalog",
                "results": as_dicts(tools[:limit]), "audit_id": aid}

    if action == "search_runtime":
        candidates = find_runtime_candidate(query)
        return {"ok": True, "tool": "sara.repository_catalog",
                "results": as_dicts(candidates[:limit]), "audit_id": aid}

    if action == "lab_tools":
        lab = load_approved_lab_tools()
        return {"ok": True, "tool": "sara.repository_catalog",
                "lab_tools": lab[:limit], "audit_id": aid}

    if action == "submodules":
        subs = load_submodules()
        return {"ok": True, "tool": "sara.repository_catalog",
                "submodules": subs[:limit], "audit_id": aid}

    if action == "risk_policy":
        risks = load_risk_policy()
        return {"ok": True, "tool": "sara.repository_catalog",
                "risk_policy": risks[:limit], "audit_id": aid}

    if action == "fallback_routes":
        routes = route_fallback(query)
        return {"ok": True, "tool": "sara.repository_catalog",
                "fallback_routes": as_dicts(routes), "audit_id": aid}

    return {"ok": False, "tool": "sara.repository_catalog",
            "error": f"unknown action: {action}", "audit_id": aid}
