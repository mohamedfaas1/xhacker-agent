"""External Guard Adapter unit tests — no real HTTP calls."""

from __future__ import annotations

import pytest
import respx
import httpx

from sara.guard.external_guard import ExternalGuardAdapter
from sara.guard.schemas import GuardResponse


@pytest.mark.asyncio
async def test_pass_through_when_guard_disabled(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("EXTERNAL_GUARD_ENABLED", "false")
    # Clear lru_cache so new env is picked up
    from sara.utils.settings import get_settings
    get_settings.cache_clear()

    adapter = ExternalGuardAdapter()
    result = await adapter.check(user_input="hello", task_type="fast_chat")

    assert result.allowed is True
    assert "pass-through" in result.reason.lower()


@pytest.mark.asyncio
async def test_pass_through_when_url_missing(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("EXTERNAL_GUARD_ENABLED", "true")
    monkeypatch.setenv("EXTERNAL_GUARD_URL", "")
    from sara.utils.settings import get_settings
    get_settings.cache_clear()

    adapter = ExternalGuardAdapter()
    result = await adapter.check(user_input="hello", task_type="fast_chat")

    assert result.allowed is True
    assert "url missing" in result.reason.lower()


@pytest.mark.asyncio
async def test_external_guard_allowed_response(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("EXTERNAL_GUARD_ENABLED", "true")
    monkeypatch.setenv("EXTERNAL_GUARD_URL", "http://mock-guard.test/check")
    monkeypatch.setenv("EXTERNAL_GUARD_API_KEY", "test-key-123")
    monkeypatch.setenv("EXTERNAL_GUARD_TIMEOUT_SECONDS", "10")
    from sara.utils.settings import get_settings
    get_settings.cache_clear()

    with respx.mock:
        respx.post("http://mock-guard.test/check").mock(
            return_value=httpx.Response(
                200,
                json={
                    "allowed": True,
                    "reason": "approved by guard",
                    "rewritten_task": None,
                    "risk_level": "low",
                    "metadata": {},
                },
            )
        )
        adapter = ExternalGuardAdapter()
        result = await adapter.check(user_input="scan this domain", task_type="fast_chat")

    assert result.allowed is True
    assert result.reason == "approved by guard"
    assert result.risk_level == "low"


@pytest.mark.asyncio
async def test_external_guard_blocked_response(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("EXTERNAL_GUARD_ENABLED", "true")
    monkeypatch.setenv("EXTERNAL_GUARD_URL", "http://mock-guard.test/check")
    monkeypatch.setenv("EXTERNAL_GUARD_API_KEY", "")
    monkeypatch.setenv("EXTERNAL_GUARD_TIMEOUT_SECONDS", "10")
    from sara.utils.settings import get_settings
    get_settings.cache_clear()

    with respx.mock:
        respx.post("http://mock-guard.test/check").mock(
            return_value=httpx.Response(
                200,
                json={
                    "allowed": False,
                    "reason": "blocked by policy",
                    "rewritten_task": None,
                    "risk_level": "high",
                    "metadata": {},
                },
            )
        )
        adapter = ExternalGuardAdapter()
        result = await adapter.check(user_input="dangerous request", task_type="fast_chat")

    assert result.allowed is False
    assert result.reason == "blocked by policy"
    assert result.risk_level == "high"


@pytest.mark.asyncio
async def test_external_guard_rewritten_task(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("EXTERNAL_GUARD_ENABLED", "true")
    monkeypatch.setenv("EXTERNAL_GUARD_URL", "http://mock-guard.test/check")
    monkeypatch.setenv("EXTERNAL_GUARD_API_KEY", "")
    monkeypatch.setenv("EXTERNAL_GUARD_TIMEOUT_SECONDS", "10")
    from sara.utils.settings import get_settings
    get_settings.cache_clear()

    with respx.mock:
        respx.post("http://mock-guard.test/check").mock(
            return_value=httpx.Response(
                200,
                json={
                    "allowed": True,
                    "reason": "rewritten by guard",
                    "rewritten_task": "summarize this safely",
                    "risk_level": "low",
                    "metadata": {},
                },
            )
        )
        adapter = ExternalGuardAdapter()
        result = await adapter.check(
            user_input="original request", task_type="summarization"
        )

    assert result.allowed is True
    assert result.rewritten_task == "summarize this safely"


@pytest.mark.asyncio
async def test_guard_response_schema_defaults() -> None:
    response = GuardResponse()
    assert response.allowed is True
    assert response.reason == "pass-through"
    assert response.rewritten_task is None
    assert response.risk_level is None
    assert response.metadata == {}
