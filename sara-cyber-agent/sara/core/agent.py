"""Sara Cyber Voice Agent — main orchestrator.

Flow:
  1. Receive request
  2. Call ExternalGuardAdapter
  3. If blocked → return guard response
  4. Build LLM messages
  5. Route to correct provider/model
  6. Return normalised response
  7. Write audit events
"""

from __future__ import annotations

from typing import Any, Dict, Optional

from sara.guard.external_guard import ExternalGuardAdapter
from sara.llm.router import MultiProviderRouter
from sara.utils.logging import write_audit_event

_SYSTEM_PROMPT = (
    "You are Sara Cyber Voice Agent. "
    "You are a multi-provider AI assistant specialised in cybersecurity workflows, "
    "coding, architecture, reports, automation, and voice-based interaction. "
    "The user's external guard system is responsible for all request policy decisions. "
    "Be accurate, structured, practical, and implementation-focused."
)


class SaraCyberAgent:
    """Main agent that orchestrates guard → router → response."""

    def __init__(self) -> None:
        self.router = MultiProviderRouter()
        self.guard = ExternalGuardAdapter()

    async def run(
        self,
        user_text: str,
        task_type: str = "fast_chat",
        preferred_provider: Optional[str] = None,
        preferred_model: Optional[str] = None,
        target: Optional[str] = None,
        temperature: float = 0.2,
        max_tokens: int = 4096,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        metadata = metadata or {}

        write_audit_event(
            "agent.request.received",
            {"task_type": task_type, "target": target, "metadata": metadata},
        )

        # Step 1 — external guard check
        guard_result = await self.guard.check(
            user_input=user_text,
            task_type=task_type,
            target=target,
            metadata=metadata,
        )

        write_audit_event(
            "agent.external_guard.result",
            {
                "allowed": guard_result.allowed,
                "reason": guard_result.reason,
                "risk_level": guard_result.risk_level,
            },
        )

        if not guard_result.allowed:
            return {
                "ok": False,
                "blocked_by": "external_guard",
                "reason": guard_result.reason,
                "risk_level": guard_result.risk_level,
                "guard": guard_result.model_dump(),
            }

        # Use rewritten task if guard provides it
        final_text = guard_result.rewritten_task or user_text

        messages = [
            {"role": "system", "content": _SYSTEM_PROMPT},
            {"role": "user", "content": final_text},
        ]

        # Step 2 — call LLM via router
        llm_response = await self.router.chat(
            task_type=task_type,
            messages=messages,
            preferred_provider=preferred_provider,
            preferred_model=preferred_model,
            temperature=temperature,
            max_tokens=max_tokens,
            metadata=metadata,
        )

        write_audit_event(
            "agent.llm.response",
            {
                "provider": llm_response.get("provider"),
                "model": llm_response.get("model"),
                "error": llm_response.get("error"),
                "latency_ms": llm_response.get("latency_ms"),
            },
        )

        return {
            "ok": llm_response.get("error") is None,
            "guard": guard_result.model_dump(),
            "llm": llm_response,
            "message": llm_response.get("content", ""),
        }
