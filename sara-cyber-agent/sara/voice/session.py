"""VoiceSession — composes STT and TTS into a single session interface."""

from __future__ import annotations

from sara.voice.stt import SpeechToText
from sara.voice.tts import TextToSpeech


class VoiceSession:
    """Combines STT and TTS for the voice loop."""

    def __init__(self) -> None:
        self.stt = SpeechToText()
        self.tts = TextToSpeech()

    async def listen_once(self) -> str:
        """Capture one utterance and return the transcribed text."""
        return await self.stt.transcribe_once()

    async def speak(self, text: str) -> None:
        """Speak the given text."""
        await self.tts.speak(text)
