"""Multi-provider LLM router.

Routes requests to the correct provider (Hugging Face / Gemini) based on task_type.
No internal guardrails — routing decisions are purely based on task type and model fit.
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional, Tuple

from sara.utils.settings import get_settings


class MultiProviderRouter:
    """Routes tasks to the best provider/model based on a routing table."""

    def __init__(self) -> None:
        self.settings = get_settings()

        # Model aliases → real model IDs
        self._hf_models: Dict[str, str] = {
            "deepseek": self.settings.hf_deepseek_model,
            "kimi": self.settings.hf_kimi_model,
            "cyber": self.settings.hf_cyber_model,
        }
        self._gemini_models: Dict[str, str] = {
            "gemini_flash": self.settings.gemini_model,
        }

        # task_type → (provider, model_alias)
        self._routes: Dict[str, Tuple[str, str]] = {
            # DeepSeek — complex reasoning
            "complex_security_reasoning": ("huggingface", "deepseek"),
            "code_security_review":       ("huggingface", "deepseek"),
            "vulnerability_analysis":     ("huggingface", "deepseek"),
            "report_reasoning":           ("huggingface", "deepseek"),
            "threat_modeling":            ("huggingface", "deepseek"),
            "deep_reasoning":             ("huggingface", "deepseek"),
            "technical_planning":         ("huggingface", "deepseek"),
            # Kimi — long context / coding / architecture
            "long_context_repo_analysis": ("huggingface", "kimi"),
            "agentic_coding":             ("huggingface", "kimi"),
            "refactoring":                ("huggingface", "kimi"),
            "debugging":                  ("huggingface", "kimi"),
            "architecture_generation":    ("huggingface", "kimi"),
            "multi_file_project_planning":("huggingface", "kimi"),
            "large_prompt_handling":      ("huggingface", "kimi"),
            # Cyber model — security specialist
            "cybersecurity_specialist_review": ("huggingface", "cyber"),
            "devops_security":                 ("huggingface", "cyber"),
            "secure_configuration_review":     ("huggingface", "cyber"),
            "finding_explanation":             ("huggingface", "cyber"),
            "security_report_review":          ("huggingface", "cyber"),
            "security_hardening_guidance":     ("huggingface", "cyber"),
            # Gemini — fast/voice/summary
            "fast_chat":                   ("gemini", "gemini_flash"),
            "voice_command_understanding": ("gemini", "gemini_flash"),
            "summarization":               ("gemini", "gemini_flash"),
            "quick_planning":              ("gemini", "gemini_flash"),
            "lightweight_reasoning":       ("gemini", "gemini_flash"),
            "assistant_response":          ("gemini", "gemini_flash"),
            "short_report_summary":        ("gemini", "gemini_flash"),
        }

    def choose_route(
        self,
        task_type: str,
        preferred_provider: Optional[str] = None,
        preferred_model: Optional[str] = None,
    ) -> Tuple[str, str]:
        """Return (provider, model_alias) for the given task."""
        if preferred_provider and preferred_model:
            return preferred_provider, preferred_model
        return self._routes.get(
            task_type,
            (self.settings.default_provider, self.settings.default_model),
        )

    def resolve_model_id(self, provider: str, model_alias: str) -> str:
        """Resolve a model alias to the actual model ID string."""
        if provider == "huggingface":
            return self._hf_models.get(model_alias, model_alias)
        if provider == "gemini":
            return self._gemini_models.get(model_alias, model_alias)
        return model_alias

    async def chat(
        self,
        task_type: str,
        messages: List[Dict[str, str]],
        preferred_provider: Optional[str] = None,
        preferred_model: Optional[str] = None,
        temperature: float = 0.2,
        max_tokens: int = 4096,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """Route and call the appropriate provider."""
        provider, model_alias = self.choose_route(
            task_type, preferred_provider, preferred_model
        )
        model_id = self.resolve_model_id(provider, model_alias)

        if provider == "huggingface":
            from sara.llm.hf_client import HuggingFaceLLMClient
            client = HuggingFaceLLMClient()
            return await client.chat(
                model=model_id,
                messages=messages,
                temperature=temperature,
                max_tokens=max_tokens,
                metadata=metadata,
            )

        if provider == "gemini":
            from sara.llm.gemini_client import GeminiClient
            client = GeminiClient()
            return await client.chat(
                model=model_id,
                messages=messages,
                temperature=temperature,
                max_tokens=max_tokens,
                metadata=metadata,
            )

        raise ValueError(f"Unsupported provider: {provider}")
