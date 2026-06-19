"""sara.imported_archives - Manifest metadata inspection for imported archives.

Read-only access to manifest, search, quarantine listing, and
admin-level metadata review. Never executes imported code.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from openclaw.runtime import audit
from openclaw.runtime.config import OPENCLAW_ROOT, admin_review_mode

MANIFEST_PATH = OPENCLAW_ROOT / "imported_archives" / "manifest.json"
QUARANTINE_DIR = OPENCLAW_ROOT / "imported_archives" / "quarantine"
MAX_RESULTS = 100


def _load_manifest() -> dict[str, Any]:
    if not MANIFEST_PATH.is_file():
        return {"archives": []}
    try:
        return json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return {"archives": []}


def _summary() -> dict[str, Any]:
    data = _load_manifest()
    archives = data.get("archives", [])
    return {
        "total": len(archives),
        "by_status": _count_by(archives, "status"),
        "by_type": _count_by(archives, "archive_type"),
        "quarantine_count": len(list(QUARANTINE_DIR.iterdir())) if QUARANTINE_DIR.is_dir() else 0,
    }


def _count_by(items: list[dict], key: str) -> dict[str, int]:
    counts: dict[str, int] = {}
    for item in items:
        val = str(item.get(key, "unknown"))
        counts[val] = counts.get(val, 0) + 1
    return counts


def _search(query: str, limit: int = 20) -> list[dict[str, Any]]:
    q = query.strip().lower()
    archives = _load_manifest().get("archives", [])
    results = []
    for arch in archives:
        searchable = json.dumps(arch, default=str).lower()
        if q in searchable:
            results.append(arch)
            if len(results) >= limit:
                break
    return results


def _list_archives(limit: int = 50, archive_type: str = "") -> list[dict[str, Any]]:
    archives = _load_manifest().get("archives", [])
    if archive_type:
        archives = [a for a in archives if a.get("archive_type") == archive_type]
    return archives[:limit]


def execute(*, action: str, query: str = "", id: int | None = None,
            status: str = "", archive_type: str = "", limit: int = 20,
            caller: str = "", channel: str = "",
            session: str = "") -> dict[str, Any]:
    action = action.strip().lower()
    limit = min(max(limit, 1), MAX_RESULTS)

    aid = audit.record_tool_call(
        tool="sara.imported_archives", caller=caller, channel=channel,
        session=session, decision="allowed", risk_level="low",
        metadata={"action": action, "limit": limit},
    )

    if action == "summary":
        return {"ok": True, "tool": "sara.imported_archives",
                "summary": _summary(), "audit_id": aid}

    if action == "list":
        return {"ok": True, "tool": "sara.imported_archives",
                "archives": _list_archives(limit, archive_type), "audit_id": aid}

    if action == "search":
        return {"ok": True, "tool": "sara.imported_archives",
                "archives": _search(query, limit), "audit_id": aid}

    if action == "quarantine":
        q_items = []
        if QUARANTINE_DIR.is_dir():
            q_items = [{"name": p.name} for p in sorted(QUARANTINE_DIR.iterdir())[:limit]]
        return {"ok": True, "tool": "sara.imported_archives",
                "quarantine": q_items, "audit_id": aid}

    if action in {"review_candidates", "detail"}:
        archives = _load_manifest().get("archives", [])
        if id is not None:
            matches = [a for a in archives if a.get("id") == id]
        else:
            matches = [a for a in archives if a.get("status") in {"pending", "skipped"}][:limit]
        return {"ok": True, "tool": "sara.imported_archives",
                "archives": matches, "audit_id": aid}

    if action in {"mark_reviewed", "mark_rejected"}:
        if not admin_review_mode():
            return {"ok": False, "tool": "sara.imported_archives",
                    "error": "admin review mode is not enabled", "audit_id": aid}
        return {"ok": True, "tool": "sara.imported_archives",
                "action": action, "id": id, "status": "metadata_only",
                "note": "review metadata recorded; runtime_allowed remains false",
                "audit_id": aid}

    return {"ok": False, "tool": "sara.imported_archives",
            "error": f"unknown action: {action}", "audit_id": aid}
