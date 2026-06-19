"""Agent orchestration tests with mocked guard and router."""

from __future__ import annotations

from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from sara.core.agent import SaraCyberAgent
from sara.guard.schemas import GuardResponse


@pytest.mark.asyncio
async def test_agent_passes_through_guard_and_calls_llm() -> None:
    guard_response = GuardResponse(
        allowed=True,
        reason="external guard disabled; pass-through mode",
        metadata={"mode": "pass_through"},
    )
    llm_response = {
        "provider": "gemini",
        "model": "gemini-3.5-flash",
        "content": "Here is the architecture plan.",
        "usage": {},
        "raw": {},
        "error": None,
        "latency_ms": 100,
        "metadata": {},
    }

    with (
        patch(
            "sara.core.agent.ExternalGuardAdapter.check",
            new_callable=AsyncMock,
            return_value=guard_response,
        ),
        patch(
            "sara.core.agent.MultiProviderRouter.chat",
            new_callable=AsyncMock,
            return_value=llm_response,
        ),
        patch("sara.core.agent.write_audit_event"),
    ):
        agent = SaraCyberAgent()
        result = await agent.run(
            user_text="Build me a project architecture",
            task_type="architecture_generation",
        )

    assert result["ok"] is True
    assert result["message"] == "Here is the architecture plan."
    assert result["llm"]["provider"] == "gemini"


@pytest.mark.asyncio
async def test_agent_stops_when_guard_blocks() -> None:
    guard_response = GuardResponse(
        allowed=False,
        reason="blocked by external policy",
        risk_level="high",
        metadata={},
    )

    with (
        patch(
            "sara.core.agent.ExternalGuardAdapter.check",
            new_callable=AsyncMock,
            return_value=guard_response,
        ),
        patch("sara.core.agent.write_audit_event"),
    ):
        agent = SaraCyberAgent()
        result = await agent.run(
            user_text="some request",
            task_type="fast_chat",
        )

    assert result["ok"] is False
    assert result["blocked_by"] == "external_guard"
    assert result["reason"] == "blocked by external policy"
    assert result["risk_level"] == "high"
    assert "llm" not in result


@pytest.mark.asyncio
async def test_agent_uses_rewritten_task_from_guard() -> None:
    guard_response = GuardResponse(
        allowed=True,
        reason="rewritten by guard",
        rewritten_task="safely summarize this content",
        metadata={},
    )
    llm_response = {
        "provider": "gemini",
        "model": "gemini-3.5-flash",
        "content": "Summary here.",
        "usage": {},
        "raw": {},
        "error": None,
        "latency_ms": 50,
        "metadata": {},
    }

    captured_messages: list = []

    async def mock_chat(task_type, messages, **kwargs):
        captured_messages.extend(messages)
        return llm_response

    with (
        patch(
            "sara.core.agent.ExternalGuardAdapter.check",
            new_callable=AsyncMock,
            return_value=guard_response,
        ),
        patch(
            "sara.core.agent.MultiProviderRouter.chat",
            side_effect=mock_chat,
        ),
        patch("sara.core.agent.write_audit_event"),
    ):
        agent = SaraCyberAgent()
        result = await agent.run(
            user_text="original unsafe request",
            task_type="summarization",
        )

    assert result["ok"] is True
    # The user message sent to LLM must be the rewritten task
    user_messages = [m for m in captured_messages if m["role"] == "user"]
    assert len(user_messages) == 1
    assert user_messages[0]["content"] == "safely summarize this content"


@pytest.mark.asyncio
async def test_agent_handles_llm_error_gracefully() -> None:
    guard_response = GuardResponse(
        allowed=True,
        reason="pass-through",
        metadata={},
    )
    llm_response = {
        "provider": "huggingface",
        "model": "deepseek-ai/DeepSeek-V4-Pro",
        "content": "",
        "usage": {},
        "raw": {},
        "error": "Connection timeout",
        "latency_ms": 30000,
        "metadata": {},
    }

    with (
        patch(
            "sara.core.agent.ExternalGuardAdapter.check",
            new_callable=AsyncMock,
            return_value=guard_response,
        ),
        patch(
            "sara.core.agent.MultiProviderRouter.chat",
            new_callable=AsyncMock,
            return_value=llm_response,
        ),
        patch("sara.core.agent.write_audit_event"),
    ):
        agent = SaraCyberAgent()
        result = await agent.run(
            user_text="Analyze this",
            task_type="deep_reasoning",
        )

    assert result["ok"] is False
    assert result["llm"]["error"] == "Connection timeout"
