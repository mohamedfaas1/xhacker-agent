"""Guard layer — External Guard Adapter schemas."""

from __future__ import annotations

from typing import Any, Dict, Optional

from pydantic import BaseModel, Field


class GuardRequest(BaseModel):
    user_input: str
    task_type: str
    target: Optional[str] = None
    metadata: Dict[str, Any] = Field(default_factory=dict)


class GuardResponse(BaseModel):
    allowed: bool = True
    reason: str = "pass-through"
    rewritten_task: Optional[str] = None
    risk_level: Optional[str] = None
    metadata: Dict[str, Any] = Field(default_factory=dict)
