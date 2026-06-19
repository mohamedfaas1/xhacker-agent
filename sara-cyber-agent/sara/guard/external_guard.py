"""External Guard Adapter.

This module provides a pass-through interface to an external guard service.
Sara does NOT implement any internal guardrails, deny lists, or safety classifiers.
All policy decisions are delegated to the external guard system configured via env vars.

Modes:
  EXTERNAL_GUARD_ENABLED=false  → pass-through (allow everything)
  EXTERNAL_GUARD_ENABLED=true + no URL → pass-through (allow everything)
  EXTERNAL_GUARD_ENABLED=true + URL set → forward request to external guard service
"""

from __future__ import annotations

from typing import Optional

import httpx

from sara.guard.schemas import GuardRequest, GuardResponse
from sara.utils.settings import get_settings


class ExternalGuardAdapter:
    """Forwards requests to an external guard service or passes through."""

    def __init__(self) -> None:
        self.settings = get_settings()

    async def check(
        self,
        user_input: str,
        task_type: str,
        target: Optional[str] = None,
        metadata: Optional[dict] = None,
    ) -> GuardResponse:
        # Guard disabled → pass-through
        if not self.settings.external_guard_enabled:
            return GuardResponse(
                allowed=True,
                reason="external guard disabled; pass-through mode",
                metadata={"mode": "pass_through"},
            )

        # Guard enabled but no URL → pass-through
        if not self.settings.external_guard_url:
            return GuardResponse(
                allowed=True,
                reason="external guard url missing; pass-through mode",
                metadata={"mode": "pass_through"},
            )

        # Build the request payload
        guard_request = GuardRequest(
            user_input=user_input,
            task_type=task_type,
            target=target,
            metadata=metadata or {},
        )

        headers: dict[str, str] = {}
        if self.settings.external_guard_api_key:
            headers["Authorization"] = f"Bearer {self.settings.external_guard_api_key}"

        async with httpx.AsyncClient(
            timeout=float(self.settings.external_guard_timeout_seconds)
        ) as client:
            response = await client.post(
                self.settings.external_guard_url,
                json=guard_request.model_dump(),
                headers=headers,
            )
            response.raise_for_status()
            data = response.json()

        return GuardResponse(**data)
