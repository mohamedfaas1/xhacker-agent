"""Speech-to-Text — SpeechRecognition (Google STT) with graceful typed fallback.

Providers:
  google (default) — free, no API key needed, uses Google's free STT endpoint
  whisper_local    — set VOICE_STT_PROVIDER=whisper_local, requires openai-whisper
  fallback         — reads from stdin (used when no microphone is found)
"""

from __future__ import annotations

import asyncio
import io
import os
from typing import Optional

from sara.utils.settings import get_settings

_settings = get_settings()


class SpeechToText:
    """Async STT wrapper. Runs blocking I/O in an executor thread."""

    def __init__(self) -> None:
        self.provider = _settings.voice_stt_provider
        self._recognizer: Optional[object] = None
        self._available = False
        self._init_error = ""
        self._try_init()

    # ── Initialise recognizer once ──────────────────────────────────────────

    def _try_init(self) -> None:
        try:
            import speech_recognition as sr  # type: ignore[import]
            # Explicitly check for pyaudio as it is required for Microphone
            import pyaudio  # type: ignore[import]
            
            self._sr = sr
            self._recognizer = sr.Recognizer()
            self._recognizer.pause_threshold = 0.8
            self._recognizer.energy_threshold = 300
            self._recognizer.dynamic_energy_threshold = True
            self._available = True
        except ImportError as e:
            self._available = False
            self._init_error = str(e)

    # ── Public async API ─────────────────────────────────────────────────────

    async def transcribe_once(self) -> str:
        """Record one utterance and return the transcribed text."""
        if self._available and self.provider != "fallback":
            loop = asyncio.get_event_loop()
            text = await loop.run_in_executor(None, self._capture_and_recognise)
            return text
        # Fallback: typed input (non-blocking via executor)
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(None, lambda: input("🎤  Type your command: "))

    # ── Blocking helpers (run in executor) ──────────────────────────────────

    def _capture_and_recognise(self) -> str:
        sr = self._sr
        rec = self._recognizer
        try:
            with sr.Microphone() as source:
                rec.adjust_for_ambient_noise(source, duration=0.3)
                audio = rec.listen(source, timeout=10, phrase_time_limit=30)
        except sr.WaitTimeoutError:
            return ""
        except Exception as e:
            # No microphone found / PyAudio device error — fall back to typed input
            return input(f"🎤 [device error: {e}] Type your command: ")

        return self._recognise(audio)

    def _recognise(self, audio: object) -> str:
        sr = self._sr
        provider = self.provider

        if provider == "whisper_local":
            try:
                import whisper  # type: ignore[import]
                model = whisper.load_model("base")
                wav_bytes = audio.get_wav_data()  # type: ignore[attr-defined]
                import tempfile
                with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp:
                    tmp.write(wav_bytes)
                    tmp_path = tmp.name
                result = model.transcribe(tmp_path)
                os.unlink(tmp_path)
                return result.get("text", "").strip()
            except Exception:
                pass  # fall through to Google

        # Default: Google free STT
        try:
            return sr.Recognizer().recognize_google(audio).strip()  # type: ignore[attr-defined]
        except sr.UnknownValueError:
            return ""
        except sr.RequestError:
            return ""
