"""Sara tool service implementations package."""

from __future__ import annotations

from typing import Any, Callable

from openclaw.runtime.services import (
    system_status,
    safe_file_read,
    report_generate,
    threat_intel_lookup,
    osint_passive_lookup,
    imported_archives,
    repository_catalog,
    llm_router,
    lab_tool_execute,
    integration_status,
    n8n_workflow_trigger,
)

SERVICES: dict[str, Callable[..., dict[str, Any]]] = {
    "sara.system_status": system_status.execute,
    "sara.safe_file_read": safe_file_read.execute,
    "sara.report_generate": report_generate.execute,
    "sara.threat_intel_lookup": threat_intel_lookup.execute,
    "sara.osint_passive_lookup": osint_passive_lookup.execute,
    "sara.imported_archives": imported_archives.execute,
    "sara.repository_catalog": repository_catalog.execute,
    "sara.llm_router": llm_router.execute,
    "sara.lab_tool_execute": lab_tool_execute.execute,
    "sara.integration_status": integration_status.execute,
    "sara.n8n_workflow_trigger": n8n_workflow_trigger.execute,
}


def dispatch_tool(tool: str, kwargs: dict[str, Any]) -> dict[str, Any]:
    """Dispatch execution to the correct service implementation."""
    executor = SERVICES.get(tool)
    if not executor:
        return {"ok": False, "tool": tool, "error": f"service not implemented: {tool}"}
    try:
        return executor(**kwargs)
    except Exception as exc:
        return {"ok": False, "tool": tool, "error": f"execution error: {exc}"}
