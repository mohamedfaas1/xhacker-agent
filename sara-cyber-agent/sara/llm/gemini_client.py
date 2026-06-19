"""Google Gemini client using google-genai SDK."""

from __future__ import annotations

import time
from typing import Any, Dict, List, Optional

from sara.utils.settings import get_settings


class GeminiClient:
    """Calls Gemini 3.5 Flash via the google-genai SDK."""

    def __init__(self) -> None:
        self.settings = get_settings()
        if not self.settings.gemini_api_key:
            raise RuntimeError(
                "GEMINI_API_KEY is not set. Add it to your .env file."
            )
        try:
            from google import genai
            self._client = genai.Client(api_key=self.settings.gemini_api_key)
        except ImportError as exc:
            raise RuntimeError(
                "google-genai package is not installed. Run: pip install google-genai"
            ) from exc

    async def chat(
        self,
        messages: List[Dict[str, str]],
        model: Optional[str] = None,
        temperature: float = 0.3,
        max_tokens: int = 4096,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        start = time.time()
        selected_model = model or self.settings.gemini_model

        try:
            # Convert chat history to a single prompt string
            parts: List[str] = []
            for msg in messages:
                role = msg.get("role", "user").upper()
                content = msg.get("content", "")
                if role == "SYSTEM":
                    parts.append(f"[SYSTEM]\n{content}")
                elif role == "ASSISTANT":
                    parts.append(f"ASSISTANT: {content}")
                else:
                    parts.append(f"USER: {content}")
            prompt = "\n\n".join(parts)

            response = self._client.models.generate_content(
                model=selected_model,
                contents=prompt,
            )
            latency_ms = int((time.time() - start) * 1000)

            content = ""
            if hasattr(response, "text"):
                content = response.text or ""

            return {
                "provider": "gemini",
                "model": selected_model,
                "content": content,
                "usage": {},
                "raw": {},
                "error": None,
                "latency_ms": latency_ms,
                "metadata": metadata or {},
            }
        except Exception as exc:
            latency_ms = int((time.time() - start) * 1000)
            return {
                "provider": "gemini",
                "model": selected_model,
                "content": "",
                "usage": {},
                "raw": {},
                "error": str(exc),
                "latency_ms": latency_ms,
                "metadata": metadata or {},
            }
