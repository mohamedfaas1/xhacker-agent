"""Hugging Face Router LLM client using OpenAI-compatible API."""

from __future__ import annotations

import time
from typing import Any, Dict, List, Optional

from openai import OpenAI

from sara.utils.settings import get_settings


class HuggingFaceLLMClient:
    """Calls Hugging Face Router via OpenAI-compatible chat completions."""

    def __init__(self) -> None:
        self.settings = get_settings()
        if not self.settings.hf_token:
            raise RuntimeError(
                "HF_TOKEN is not set. Add it to your .env file."
            )
        # OpenAI SDK pointed at HF Router
        self._client = OpenAI(
            base_url=self.settings.hf_base_url,
            api_key=self.settings.hf_token,
        )

    async def chat(
        self,
        model: str,
        messages: List[Dict[str, str]],
        temperature: float = 0.2,
        max_tokens: int = 4096,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        start = time.time()
        try:
            completion = self._client.chat.completions.create(
                model=model,
                messages=messages,  # type: ignore[arg-type]
                temperature=temperature,
                max_tokens=max_tokens,
            )
            latency_ms = int((time.time() - start) * 1000)
            content = ""
            if completion.choices:
                content = completion.choices[0].message.content or ""

            usage: Dict[str, Any] = {}
            if getattr(completion, "usage", None):
                usage = {
                    "prompt_tokens": getattr(completion.usage, "prompt_tokens", None),
                    "completion_tokens": getattr(completion.usage, "completion_tokens", None),
                    "total_tokens": getattr(completion.usage, "total_tokens", None),
                }

            raw: Dict[str, Any] = {}
            if hasattr(completion, "model_dump"):
                raw = completion.model_dump()

            return {
                "provider": "huggingface",
                "model": model,
                "content": content,
                "usage": usage,
                "raw": raw,
                "error": None,
                "latency_ms": latency_ms,
                "metadata": metadata or {},
            }
        except Exception as exc:
            latency_ms = int((time.time() - start) * 1000)
            return {
                "provider": "huggingface",
                "model": model,
                "content": "",
                "usage": {},
                "raw": {},
                "error": str(exc),
                "latency_ms": latency_ms,
                "metadata": metadata or {},
            }
