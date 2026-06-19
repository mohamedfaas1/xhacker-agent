"""Text-to-Speech — pyttsx3 (offline) → gTTS+pygame fallback → print fallback.

Providers (VOICE_TTS_PROVIDER env var):
  pyttsx3  (default)  — fully offline, no network required
  gtts                — Google TTS, requires internet, uses pygame for playback
  print               — silent mode, only prints to console
"""

from __future__ import annotations

import asyncio
import os
import tempfile
from typing import Optional

from sara.utils.settings import get_settings

_settings = get_settings()


class TextToSpeech:
    """Async TTS wrapper. Runs blocking audio I/O in an executor thread."""

    def __init__(self) -> None:
        self.provider = _settings.voice_tts_provider
        self._engine: Optional[object] = None
        self._pyttsx3_ok = False
        self._try_init_pyttsx3()

    # ── Initialise pyttsx3 once ──────────────────────────────────────────────

    def _try_init_pyttsx3(self) -> None:
        if self.provider not in ("pyttsx3", "placeholder"):
            return
        try:
            import pyttsx3  # type: ignore[import]
            engine = pyttsx3.init()
            engine.setProperty("rate", 165)
            engine.setProperty("volume", 0.95)
            # Try to pick a female voice if available
            voices = engine.getProperty("voices")
            for v in voices:
                if "female" in v.name.lower() or "zira" in v.name.lower():
                    engine.setProperty("voice", v.id)
                    break
            self._engine = engine
            self._pyttsx3_ok = True
        except Exception:
            self._pyttsx3_ok = False

    # ── Public async API ─────────────────────────────────────────────────────

    async def speak(self, text: str) -> None:
        """Convert text to speech asynchronously."""
        if not text.strip():
            return
        loop = asyncio.get_event_loop()
        await loop.run_in_executor(None, self._speak_blocking, text)

    # ── Blocking helpers ─────────────────────────────────────────────────────

    def _speak_blocking(self, text: str) -> None:
        provider = self.provider

        if (provider in ("pyttsx3", "placeholder")) and self._pyttsx3_ok:
            self._speak_pyttsx3(text)
            return

        if provider == "gtts":
            self._speak_gtts(text)
            return

        # Silent fallback — just print
        print(f"🔊 [TTS] {text}")

    def _speak_pyttsx3(self, text: str) -> None:
        try:
            engine = self._engine
            engine.say(text)  # type: ignore[union-attr]
            engine.runAndWait()  # type: ignore[union-attr]
        except Exception:
            print(f"🔊 [TTS] {text}")

    def _speak_gtts(self, text: str) -> None:
        try:
            from gtts import gTTS  # type: ignore[import]
            import pygame  # type: ignore[import]

            tts = gTTS(text=text, lang="en", slow=False)
            with tempfile.NamedTemporaryFile(suffix=".mp3", delete=False) as fp:
                tts.save(fp.name)
                tmp_path = fp.name

            pygame.mixer.init()
            pygame.mixer.music.load(tmp_path)
            pygame.mixer.music.play()
            while pygame.mixer.music.get_busy():
                pygame.time.Clock().tick(10)
            pygame.mixer.quit()
            os.unlink(tmp_path)
        except Exception:
            print(f"🔊 [TTS] {text}")
