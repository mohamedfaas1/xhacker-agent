"""Sara Voice Interface — hands-free local voice assistant loop with wake-word support.

Runs continuously on your machine. When you say "ساره" or "Sara", it wakes up,
listens to your command, processes it via the agent, and speaks the response.
"""

from __future__ import annotations

import asyncio
import os
import sys
from typing import List, Optional

import typer
from dotenv import load_dotenv
from rich.console import Console
from rich.panel import Panel

from sara.core.agent import SaraCyberAgent
from sara.voice.session import VoiceSession

load_dotenv()

app = typer.Typer(
    help="Sara Local Voice Assistant — runs in the background and responds to wake-words.",
    no_args_is_help=True,
)
console = Console()

# Arabic and English wake words
DEFAULT_WAKE_WORDS = [
    "sara", "سارة", "ساره", "يا سارة", "يا ساره",
    "hey sara", "hi sara", "يا مساعد", "يا حاسوب"
]

BANNER = """
[bold cyan]
  ██████╗  █████╗ ██████╗  █████╗ 
 ██╔════╝ ██╔══██╗██╔══██╗██╔══██╗
 ╚█████╗  ███████║██████╔╝███████║
  ╚═══██╗ ██╔══██║██╔══██╗██╔══██║
 ██████╔╝ ██║  ██║██║  ██║██║  ██║
 ╚═════╝  ╚═╝  ╚═╝╚═╝  ╚═╝╚═╝  ╚═╝
[/bold cyan]
[bold white]Desktop Voice Assistant Mode[/bold white] [dim](Continuous Background Listener)[/dim]
"""

@app.command()
def start(
    task_type: str = typer.Option(
        "voice_command_understanding",
        "--task-type", "-t",
        help="Default task type for voice requests.",
    ),
    wake_words: Optional[str] = typer.Option(
        None,
        "--wake-words",
        help="Comma-separated wake words list.",
    ),
    verbose: bool = typer.Option(False, "--verbose", "-v", help="Show full agent logs."),
) -> None:
    """Start the continuous hands-free voice assistant loop."""
    
    # Parse wake words
    words_list = DEFAULT_WAKE_WORDS
    if wake_words:
        words_list = [w.strip().lower() for w in wake_words.split(",")]

    async def _run_assistant() -> None:
        console.print(BANNER)
        console.print(
            Panel(
                f"[bold green]Wake words monitored:[/bold green] {', '.join(words_list)}\n"
                f"[bold cyan]Task Type:[/bold cyan] {task_type}\n"
                f"[dim]Speak to your microphone. Call 'Sara' or 'سارة' to begin.[/dim]",
                title="🎙️  Sara Desktop Daemon Active",
                border_style="cyan",
            )
        )

        sara = SaraCyberAgent()
        voice_session = VoiceSession()

        if not voice_session.stt._available:
            err_msg = voice_session.stt._init_error
            console.print("[red]⚠️  Microphone/STT system not detected.[/red]")
            if "pyaudio" in err_msg.lower():
                console.print(
                    "\n[bold yellow]💡 Missing PyAudio dependency (required for mic input).[/bold yellow]\n"
                    "Please run the following commands to install it on Linux:\n\n"
                    "  [bold cyan]sudo apt update && sudo apt install -y portaudio19-dev python3-pyaudio[/bold cyan]\n"
                    "  [bold cyan]pip install pyaudio SpeechRecognition[/bold cyan]\n"
                )
            else:
                console.print(f"[dim]Reason: {err_msg}[/dim]\n")
            console.print("[yellow]Falling back to keyboard typing loop...[/yellow]\n")
        else:
            console.print("[green]✅ Microphone active. Continuous listening started...[/green]\n")
            await voice_session.speak("Systems online. I am listening.")

        while True:
            try:
                # 1. Listen in background for wake word or command
                if voice_session.stt._available:
                    console.print("[dim]🎧 Listening in background...[/dim]", end="\r")
                    phrase = await voice_session.listen_once()
                    if not phrase.strip():
                        continue
                    
                    phrase_lower = phrase.lower()
                    
                    # Check if the phrase contains any wake words
                    triggered = False
                    matched_word = ""
                    for word in words_list:
                        if word in phrase_lower:
                            triggered = True
                            matched_word = word
                            break
                    
                    if not triggered:
                        if verbose:
                            console.print(f"[dim]Ignored (no wake word): {phrase}[/dim]")
                        continue
                    
                    # Clean the phrase: extract the command after the wake word
                    command = phrase
                    idx = phrase_lower.find(matched_word)
                    if idx != -1:
                        command = phrase[idx + len(matched_word):].strip()
                        command = command.lstrip("،,.- ")

                    # If the command is empty, it means they just said "Sara", so ask for the command
                    if not command:
                        console.print("\n[bold cyan]🔊 Sara:[/bold cyan] Yes? I'm listening... (نعم، أنا أستمع)")
                        await voice_session.speak("Yes? I am listening.")
                        
                        console.print("[bold cyan]🎤 Speak command...[/bold cyan]")
                        command = await voice_session.listen_once()
                        if not command.strip():
                            continue
                    
                    console.print(f"\n[bold green]🗣️  You (Wake detected via '{matched_word}'):[/bold green] {command}")
                    
                else:
                    # Keyboard Fallback
                    command = input("🎤  [No microphone] Type command: ")
                    if not command.strip():
                        continue

                # 2. Run through Sara Agent
                with console.status("[bold cyan]Processing security task...[/bold cyan]"):
                    result = await sara.run(
                        user_text=command,
                        task_type=task_type,
                    )

                if not result.get("ok"):
                    reason = result.get("reason", "blocked")
                    console.print(Panel(f"[red]{reason}[/red]", title="❌ Request Blocked", border_style="red"))
                    await voice_session.speak(f"Request blocked: {reason}")
                    continue

                response = result.get("message", "")
                llm = result.get("llm", {})

                # 3. Print & Speak response
                console.print(
                    Panel(
                        response,
                        title="[bold cyan]Sara[/bold cyan]",
                        border_style="cyan",
                        subtitle=f"[dim]Engine: {llm.get('provider','?')} ({llm.get('model','?')}) | Latency: {llm.get('latency_ms', 0)}ms[/dim]",
                    )
                )

                await voice_session.speak(response)

            except KeyboardInterrupt:
                console.print("\n[yellow]👋 Desktop voice assistant stopped.[/yellow]")
                break
            except Exception as exc:
                console.print(f"[red]Error in voice loop: {exc}[/red]")
                await asyncio.sleep(1)

    asyncio.run(_run_assistant())


@app.command()
def test_mic() -> None:
    """Diagnostic command to test your microphone and local speakers."""
    from sara.voice.tts import TextToSpeech
    from sara.voice.stt import SpeechToText

    async def _test() -> None:
        console.print("[cyan]1. Testing Audio Output (TTS)...[/cyan]")
        tts = TextToSpeech()
        await tts.speak("Testing speakers. One, two, three. Audio is working.")
        console.print("[green]TTS test complete.[/green]\n")

        console.print("[cyan]2. Testing Microphone Input (STT)...[/cyan]")
        stt = SpeechToText()
        if not stt._available:
            console.print("[red]❌ Microphone library not initialized correctly.[/red]")
            err_msg = stt._init_error
            if "pyaudio" in err_msg.lower():
                console.print(
                    "\n[bold yellow]💡 Missing PyAudio dependency.[/bold yellow]\n"
                    "Install it using:\n"
                    "  [bold cyan]sudo apt install portaudio19-dev python3-pyaudio && pip install pyaudio SpeechRecognition[/bold cyan]\n"
                )
            return
        
        console.print("[bold yellow]🎤 Say something into your microphone now...[/bold yellow]")
        result = await stt.transcribe_once()
        console.print(f"[green]Parsed Speech:[/green] '{result}'")
        console.print("[green]Mic test complete.[/green]")

    asyncio.run(_test())


if __name__ == "__main__":
    app()
