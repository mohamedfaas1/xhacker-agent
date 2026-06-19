"""LLM layer schemas."""

from __future__ import annotations

from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field


class ChatMessage(BaseModel):
    role: str
    content: str


class LLMRequest(BaseModel):
    task_type: str = "fast_chat"
    messages: List[ChatMessage]
    preferred_provider: Optional[str] = None
    preferred_model: Optional[str] = None
    temperature: float = 0.2
    max_tokens: int = 4096
    metadata: Dict[str, Any] = Field(default_factory=dict)


class LLMResponse(BaseModel):
    provider: str
    model: str
    content: str
    usage: Dict[str, Any] = Field(default_factory=dict)
    raw: Dict[str, Any] = Field(default_factory=dict)
    error: Optional[str] = None
    latency_ms: int = 0
    metadata: Dict[str, Any] = Field(default_factory=dict)
