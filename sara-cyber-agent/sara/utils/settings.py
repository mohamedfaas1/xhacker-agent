"""Centralised settings — loads from .env via pydantic-settings."""

from __future__ import annotations

from functools import lru_cache
from typing import Optional

from dotenv import load_dotenv
from pydantic import Field
from pydantic_settings import BaseSettings

load_dotenv()


class Settings(BaseSettings):
    # App
    app_env: str = Field(default="development", alias="APP_ENV")
    app_name: str = Field(default="Sara Cyber Voice Agent", alias="APP_NAME")
    app_host: str = Field(default="0.0.0.0", alias="APP_HOST")
    app_port: int = Field(default=8000, alias="APP_PORT")
    log_level: str = Field(default="INFO", alias="LOG_LEVEL")

    # Hugging Face
    hf_token: Optional[str] = Field(default=None, alias="HF_TOKEN")
    hf_base_url: str = Field(
        default="https://router.huggingface.co/v1",
        alias="HF_BASE_URL",
    )
    hf_deepseek_model: str = Field(
        default="deepseek-ai/DeepSeek-V4-Pro",
        alias="HF_DEEPSEEK_MODEL",
    )
    hf_kimi_model: str = Field(
        default="moonshotai/Kimi-K2.6",
        alias="HF_KIMI_MODEL",
    )
    hf_cyber_model: str = Field(
        default="DeepHat/DeepHat-V1-7B",
        alias="HF_CYBER_MODEL",
    )

    # Gemini
    gemini_api_key: Optional[str] = Field(default=None, alias="GEMINI_API_KEY")
    gemini_model: str = Field(default="gemini-3.5-flash", alias="GEMINI_MODEL")

    # Routing defaults
    default_provider: str = Field(default="huggingface", alias="DEFAULT_PROVIDER")
    default_model: str = Field(default="deepseek", alias="DEFAULT_MODEL")

    # External Guard
    external_guard_enabled: bool = Field(default=False, alias="EXTERNAL_GUARD_ENABLED")
    external_guard_url: Optional[str] = Field(default=None, alias="EXTERNAL_GUARD_URL")
    external_guard_api_key: Optional[str] = Field(
        default=None, alias="EXTERNAL_GUARD_API_KEY"
    )
    external_guard_timeout_seconds: int = Field(
        default=30, alias="EXTERNAL_GUARD_TIMEOUT_SECONDS"
    )

    # Audit
    audit_log_path: str = Field(default="./logs/audit.jsonl", alias="AUDIT_LOG_PATH")

    # Voice
    voice_stt_provider: str = Field(default="placeholder", alias="VOICE_STT_PROVIDER")
    voice_tts_provider: str = Field(default="placeholder", alias="VOICE_TTS_PROVIDER")

    # Limits
    request_timeout_seconds: int = Field(default=60, alias="REQUEST_TIMEOUT_SECONDS")
    max_output_chars: int = Field(default=20000, alias="MAX_OUTPUT_CHARS")

    model_config = {"populate_by_name": True, "extra": "ignore"}


@lru_cache
def get_settings() -> Settings:
    return Settings()
