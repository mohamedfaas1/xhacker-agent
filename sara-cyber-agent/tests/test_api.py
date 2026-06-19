"""API endpoint tests using FastAPI TestClient."""

from __future__ import annotations

from unittest.mock import AsyncMock, patch

import pytest
from fastapi.testclient import TestClient


@pytest.fixture
def client():
    # Patch agent.run so no real LLM calls are made
    with patch("sara.core.agent.SaraCyberAgent.run", new_callable=AsyncMock) as mock_run:
        mock_run.return_value = {
            "ok": True,
            "guard": {
                "allowed": True,
                "reason": "external guard disabled; pass-through mode",
                "rewritten_task": None,
                "risk_level": None,
                "metadata": {"mode": "pass_through"},
            },
            "llm": {
                "provider": "gemini",
                "model": "gemini-3.5-flash",
                "content": "This is a test response.",
                "usage": {},
                "raw": {},
                "error": None,
                "latency_ms": 42,
                "metadata": {},
            },
            "message": "This is a test response.",
        }
        from apps.api.main import app
        with TestClient(app) as c:
            yield c


def test_health_endpoint(client: TestClient) -> None:
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "ok"
    assert "huggingface" in data["providers"]
    assert "gemini" in data["providers"]
    assert data["guard"] == "external_adapter_only"


def test_chat_endpoint_returns_ok(client: TestClient) -> None:
    response = client.post(
        "/agent/chat",
        json={"message": "Hello Sara", "task_type": "fast_chat"},
    )
    assert response.status_code == 200
    data = response.json()
    assert data["ok"] is True
    assert "message" in data


def test_chat_endpoint_has_llm_section(client: TestClient) -> None:
    response = client.post(
        "/agent/chat",
        json={"message": "Build me an architecture", "task_type": "architecture_generation"},
    )
    assert response.status_code == 200
    data = response.json()
    assert "llm" in data
    assert "provider" in data["llm"]
    assert "model" in data["llm"]


def test_tools_list_endpoint(client: TestClient) -> None:
    response = client.get("/tools")
    assert response.status_code == 200
    data = response.json()
    assert "headers_checker" in data
    assert "tls_checker" in data
    assert "dependency_scanner" in data
    assert "code_reviewer" in data
    assert "log_analyzer" in data
    assert "report_generator" in data


def test_tool_run_endpoint(client: TestClient) -> None:
    response = client.post(
        "/tools/headers_checker/run",
        json={"inputs": {"domain": "example.com"}},
    )
    assert response.status_code == 200
    data = response.json()
    assert data["ok"] is True
    assert data["tool"] == "headers_checker"


def test_tool_run_unknown_tool(client: TestClient) -> None:
    response = client.post(
        "/tools/nonexistent_tool/run",
        json={"inputs": {}},
    )
    assert response.status_code == 200
    data = response.json()
    assert data["ok"] is False
    assert "error" in data
