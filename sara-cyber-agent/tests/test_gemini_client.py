"""Gemini client tests — mocked, no real API calls."""
from __future__ import annotations
from unittest.mock import MagicMock, patch
import pytest


@pytest.mark.asyncio
async def test_gemini_client_raises_if_no_key(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "")
    from sara.utils.settings import get_settings
    get_settings.cache_clear()
    from sara.llm.gemini_client import GeminiClient
    with pytest.raises(RuntimeError, match="GEMINI_API_KEY"):
        GeminiClient()


@pytest.mark.asyncio
async def test_gemini_client_normalized_response(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "fake-gemini-key")
    monkeypatch.setenv("GEMINI_MODEL", "gemini-3.5-flash")
    from sara.utils.settings import get_settings
    get_settings.cache_clear()

    mock_response = MagicMock()
    mock_response.text = "Gemini says hello"

    mock_genai = MagicMock()
    mock_genai.Client.return_value.models.generate_content.return_value = mock_response

    with patch.dict("sys.modules", {"google": MagicMock(genai=mock_genai), "google.genai": mock_genai}):
        from sara.llm import gemini_client as gc_module
        gc_module.get_settings = get_settings
        from sara.llm.gemini_client import GeminiClient
        client = GeminiClient.__new__(GeminiClient)
        client.settings = get_settings()
        client._client = mock_genai.Client.return_value
        result = await client.chat(messages=[{"role": "user", "content": "hi"}])

    assert result["provider"] == "gemini"
    assert result["content"] == "Gemini says hello"
    assert result["error"] is None
