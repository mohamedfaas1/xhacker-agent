"""HuggingFace client unit tests — mocked OpenAI responses."""
from __future__ import annotations
from types import SimpleNamespace
from unittest.mock import MagicMock, patch
import pytest
from sara.llm.hf_client import HuggingFaceLLMClient


@pytest.fixture
def hf_client(monkeypatch):
    monkeypatch.setenv("HF_TOKEN", "hf-fake-token-for-testing")
    from sara.utils.settings import get_settings
    get_settings.cache_clear()
    return HuggingFaceLLMClient()


@pytest.mark.asyncio
async def test_hf_client_normalized_response(hf_client):
    mock_choice = SimpleNamespace(message=SimpleNamespace(content="Test response"))
    mock_usage = SimpleNamespace(prompt_tokens=10, completion_tokens=20, total_tokens=30)
    mock_completion = MagicMock()
    mock_completion.choices = [mock_choice]
    mock_completion.usage = mock_usage
    mock_completion.model_dump.return_value = {}

    with patch.object(hf_client._client.chat.completions, "create", return_value=mock_completion):
        result = await hf_client.chat(
            model="deepseek-ai/DeepSeek-V4-Pro",
            messages=[{"role": "user", "content": "hello"}],
        )

    assert result["provider"] == "huggingface"
    assert result["content"] == "Test response"
    assert result["error"] is None


@pytest.mark.asyncio
async def test_hf_client_handles_error(hf_client):
    with patch.object(hf_client._client.chat.completions, "create",
                      side_effect=Exception("Connection refused")):
        result = await hf_client.chat(model="model", messages=[])
    assert result["error"] == "Connection refused"
    assert result["content"] == ""


def test_hf_client_raises_if_no_token(monkeypatch):
    monkeypatch.setenv("HF_TOKEN", "")
    from sara.utils.settings import get_settings
    get_settings.cache_clear()
    with pytest.raises(RuntimeError, match="HF_TOKEN"):
        HuggingFaceLLMClient()
