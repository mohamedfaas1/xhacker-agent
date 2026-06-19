"""Sara CLI — terminal interface using Typer + Rich."""

from __future__ import annotations

import asyncio
from typing import Optional

import typer
from dotenv import load_dotenv
from rich.console import Console
from rich.panel import Panel
from rich.table import Table

from sara.core.agent import SaraCyberAgent

load_dotenv()

app = typer.Typer(help="Sara Cyber Voice Agent CLI")
console = Console()


@app.command()
def chat(
    message: str = typer.Argument(..., help="Your message to Sara"),
    task_type: str = typer.Option("fast_chat", "--task-type", "-t", help="Task type"),
    provider: Optional[str] = typer.Option(None, "--provider", "-p", help="Force provider"),
    model: Optional[str] = typer.Option(None, "--model", "-m", help="Force model alias"),
    target: Optional[str] = typer.Option(None, "--target", help="Target (domain/path)"),
    temperature: float = typer.Option(0.2, "--temperature"),
    max_tokens: int = typer.Option(4096, "--max-tokens"),
) -> None:
    """Send a message to Sara and receive a response."""

    async def _run() -> None:
        sara = SaraCyberAgent()
        with console.status("[bold cyan]Sara is thinking...[/bold cyan]"):
            result = await sara.run(
                user_text=message,
                task_type=task_type,
                preferred_provider=provider,
                preferred_model=model,
                target=target,
                temperature=temperature,
                max_tokens=max_tokens,
            )

        if not result.get("ok"):
            console.print(
                Panel(
                    f"[red]Blocked by external guard[/red]\n{result.get('reason', '')}",
                    title="❌ Blocked",
                )
            )
            return

        llm = result.get("llm", {})
        console.print(
            Panel(
                f"[green]Provider:[/green] {llm.get('provider')}  "
                f"[cyan]Model:[/cyan] {llm.get('model')}  "
                f"[yellow]Latency:[/yellow] {llm.get('latency_ms')}ms",
                title="✅ Sara Response",
            )
        )
        console.print(result.get("message", ""))

    asyncio.run(_run())


@app.command()
def models() -> None:
    """List all available models and their task types."""
    table = Table(title="Available Models", show_header=True)
    table.add_column("Provider", style="cyan")
    table.add_column("Alias", style="green")
    table.add_column("Model ID", style="white")
    table.add_column("Best For", style="yellow")

    table.add_row(
        "Hugging Face", "deepseek",
        "deepseek-ai/DeepSeek-V4-Pro",
        "reasoning, security, reports",
    )
    table.add_row(
        "Hugging Face", "kimi",
        "moonshotai/Kimi-K2.6",
        "architecture, coding, long context",
    )
    table.add_row(
        "Hugging Face", "cyber",
        "DeepHat/DeepHat-V1-7B (configurable)",
        "security review, hardening, findings",
    )
    table.add_row(
        "Gemini", "gemini_flash",
        "gemini-3.5-flash",
        "fast chat, voice, summarization",
    )
    console.print(table)


if __name__ == "__main__":
    app()
