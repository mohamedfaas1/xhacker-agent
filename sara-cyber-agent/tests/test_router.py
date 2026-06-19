"""Router unit tests — no real API calls."""

from __future__ import annotations

import pytest

from sara.llm.router import MultiProviderRouter


@pytest.fixture(autouse=True)
def clear_settings_cache() -> None:
    from sara.utils.settings import get_settings
    get_settings.cache_clear()


def test_router_routes_deepseek_for_complex_security() -> None:
    router = MultiProviderRouter()
    provider, model = router.choose_route("complex_security_reasoning")
    assert provider == "huggingface"
    assert model == "deepseek"


def test_router_routes_deepseek_for_code_review() -> None:
    router = MultiProviderRouter()
    provider, model = router.choose_route("code_security_review")
    assert provider == "huggingface"
    assert model == "deepseek"


def test_router_routes_deepseek_for_vulnerability_analysis() -> None:
    router = MultiProviderRouter()
    provider, model = router.choose_route("vulnerability_analysis")
    assert provider == "huggingface"
    assert model == "deepseek"


def test_router_routes_deepseek_for_threat_modeling() -> None:
    router = MultiProviderRouter()
    provider, model = router.choose_route("threat_modeling")
    assert provider == "huggingface"
    assert model == "deepseek"


def test_router_routes_kimi_for_architecture() -> None:
    router = MultiProviderRouter()
    provider, model = router.choose_route("architecture_generation")
    assert provider == "huggingface"
    assert model == "kimi"


def test_router_routes_kimi_for_agentic_coding() -> None:
    router = MultiProviderRouter()
    provider, model = router.choose_route("agentic_coding")
    assert provider == "huggingface"
    assert model == "kimi"


def test_router_routes_kimi_for_debugging() -> None:
    router = MultiProviderRouter()
    provider, model = router.choose_route("debugging")
    assert provider == "huggingface"
    assert model == "kimi"


def test_router_routes_kimi_for_refactoring() -> None:
    router = MultiProviderRouter()
    provider, model = router.choose_route("refactoring")
    assert provider == "huggingface"
    assert model == "kimi"


def test_router_routes_cyber_for_security_review() -> None:
    router = MultiProviderRouter()
    provider, model = router.choose_route("cybersecurity_specialist_review")
    assert provider == "huggingface"
    assert model == "cyber"


def test_router_routes_cyber_for_devops() -> None:
    router = MultiProviderRouter()
    provider, model = router.choose_route("devops_security")
    assert provider == "huggingface"
    assert model == "cyber"


def test_router_routes_cyber_for_hardening() -> None:
    router = MultiProviderRouter()
    provider, model = router.choose_route("security_hardening_guidance")
    assert provider == "huggingface"
    assert model == "cyber"


def test_router_routes_gemini_for_fast_chat() -> None:
    router = MultiProviderRouter()
    provider, model = router.choose_route("fast_chat")
    assert provider == "gemini"
    assert model == "gemini_flash"


def test_router_routes_gemini_for_summarization() -> None:
    router = MultiProviderRouter()
    provider, model = router.choose_route("summarization")
    assert provider == "gemini"
    assert model == "gemini_flash"


def test_router_routes_gemini_for_voice() -> None:
    router = MultiProviderRouter()
    provider, model = router.choose_route("voice_command_understanding")
    assert provider == "gemini"
    assert model == "gemini_flash"


def test_router_falls_back_to_default_for_unknown_task(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("DEFAULT_PROVIDER", "huggingface")
    monkeypatch.setenv("DEFAULT_MODEL", "deepseek")
    router = MultiProviderRouter()
    provider, model = router.choose_route("completely_unknown_task_xyz")
    assert provider == "huggingface"
    assert model == "deepseek"


def test_router_preferred_override_takes_priority() -> None:
    router = MultiProviderRouter()
    provider, model = router.choose_route(
        "summarization",
        preferred_provider="huggingface",
        preferred_model="kimi",
    )
    assert provider == "huggingface"
    assert model == "kimi"


def test_resolve_model_id_deepseek(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("HF_DEEPSEEK_MODEL", "deepseek-ai/DeepSeek-V4-Pro")
    router = MultiProviderRouter()
    assert router.resolve_model_id("huggingface", "deepseek") == "deepseek-ai/DeepSeek-V4-Pro"


def test_resolve_model_id_kimi(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("HF_KIMI_MODEL", "moonshotai/Kimi-K2.6")
    router = MultiProviderRouter()
    assert router.resolve_model_id("huggingface", "kimi") == "moonshotai/Kimi-K2.6"


def test_resolve_model_id_cyber_default(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("HF_CYBER_MODEL", "DeepHat/DeepHat-V1-7B")
    router = MultiProviderRouter()
    assert router.resolve_model_id("huggingface", "cyber") == "DeepHat/DeepHat-V1-7B"


def test_resolve_model_id_cyber_whiterabbitneo(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("HF_CYBER_MODEL", "WhiteRabbitNeo/WhiteRabbitNeo-V3-7B")
    router = MultiProviderRouter()
    assert router.resolve_model_id("huggingface", "cyber") == "WhiteRabbitNeo/WhiteRabbitNeo-V3-7B"
