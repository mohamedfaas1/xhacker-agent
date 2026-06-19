"""FastAPI REST API for Sara Cyber Voice Agent — with Dashboard + WebSocket."""

from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any, Dict, List, Optional

from dotenv import load_dotenv
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.responses import FileResponse, HTMLResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from sara.core.agent import SaraCyberAgent
from sara.tools.registry import ToolRegistry

load_dotenv()

app = FastAPI(
    title="Sara Cyber Voice Agent",
    version="1.0.0",
    description="Multi-provider AI voice assistant — Hugging Face + Gemini + External Guard.",
)

agent = SaraCyberAgent()
tool_registry = ToolRegistry()

# ── Static files (dashboard) ──────────────────────────────────────────────────
_STATIC_DIR = Path(__file__).parent / "static"
_STATIC_DIR.mkdir(exist_ok=True)


# ── Request schemas ────────────────────────────────────────────────────────────

class ChatRequest(BaseModel):
    message: str
    task_type: str = "fast_chat"
    preferred_provider: Optional[str] = None
    preferred_model: Optional[str] = None
    target: Optional[str] = None
    temperature: float = 0.2
    max_tokens: int = 4096
    metadata: Dict[str, Any] = Field(default_factory=dict)


class ToolRunRequest(BaseModel):
    inputs: Dict[str, Any] = Field(default_factory=dict)


# ── WebSocket connection manager ──────────────────────────────────────────────

class ConnectionManager:
    def __init__(self) -> None:
        self.active: List[WebSocket] = []

    async def connect(self, ws: WebSocket) -> None:
        await ws.accept()
        self.active.append(ws)

    def disconnect(self, ws: WebSocket) -> None:
        self.active.remove(ws)

    async def send(self, ws: WebSocket, data: dict) -> None:
        await ws.send_text(json.dumps(data, ensure_ascii=False))


manager = ConnectionManager()


# ── REST endpoints ─────────────────────────────────────────────────────────────

@app.get("/health")
async def health() -> Dict[str, Any]:
    return {
        "status": "ok",
        "service": "Sara Cyber Voice Agent",
        "version": "1.0.0",
        "providers": ["huggingface", "gemini"],
        "guard": "external_adapter_only",
        "models": {
            "deepseek": "deepseek-ai/DeepSeek-V4-Pro",
            "kimi": "moonshotai/Kimi-K2.6",
            "cyber": os.getenv("HF_CYBER_MODEL", "DeepHat/DeepHat-V1-7B"),
            "gemini": os.getenv("GEMINI_MODEL", "gemini-3.5-flash"),
        },
    }


@app.post("/agent/chat")
async def chat(req: ChatRequest) -> Dict[str, Any]:
    return await agent.run(
        user_text=req.message,
        task_type=req.task_type,
        preferred_provider=req.preferred_provider,
        preferred_model=req.preferred_model,
        target=req.target,
        temperature=req.temperature,
        max_tokens=req.max_tokens,
        metadata=req.metadata,
    )


@app.get("/tools")
async def list_tools() -> Dict[str, Any]:
    return tool_registry.list_tools()


@app.post("/tools/{tool_name}/run")
async def run_tool(tool_name: str, req: ToolRunRequest) -> Dict[str, Any]:
    return await tool_registry.run_tool(tool_name, req.inputs)


@app.get("/audit")
async def get_audit_log(limit: int = 50) -> Dict[str, Any]:
    """Return the last N audit log entries."""
    audit_path = os.getenv("AUDIT_LOG_PATH", "./logs/audit.jsonl")
    events: List[dict] = []
    try:
        with open(audit_path, "r", encoding="utf-8") as fh:
            lines = fh.readlines()
        for line in reversed(lines[-limit:]):
            line = line.strip()
            if line and not line.startswith("#"):
                try:
                    events.append(json.loads(line))
                except json.JSONDecodeError:
                    pass
    except FileNotFoundError:
        pass
    return {"events": events, "total": len(events)}


# ── WebSocket — real-time chat ────────────────────────────────────────────────

@app.websocket("/ws/chat")
async def websocket_chat(ws: WebSocket) -> None:
    await manager.connect(ws)
    try:
        while True:
            raw = await ws.receive_text()
            try:
                payload = json.loads(raw)
            except json.JSONDecodeError:
                await manager.send(ws, {"error": "Invalid JSON"})
                continue

            message = payload.get("message", "").strip()
            task_type = payload.get("task_type", "fast_chat")

            if not message:
                continue

            # Send typing indicator
            await manager.send(ws, {"type": "typing", "status": True})

            try:
                result = await agent.run(
                    user_text=message,
                    task_type=task_type,
                )
                await manager.send(ws, {
                    "type": "response",
                    "ok": result.get("ok"),
                    "message": result.get("message", ""),
                    "provider": result.get("llm", {}).get("provider", ""),
                    "model": result.get("llm", {}).get("model", ""),
                    "latency_ms": result.get("llm", {}).get("latency_ms", 0),
                    "task_type": task_type,
                    "guard": result.get("guard", {}),
                    "blocked": not result.get("ok"),
                    "reason": result.get("reason", ""),
                })
            except Exception as exc:
                await manager.send(ws, {"type": "error", "error": str(exc)})

            await manager.send(ws, {"type": "typing", "status": False})

    except WebSocketDisconnect:
        manager.disconnect(ws)


# ── Dashboard HTML ────────────────────────────────────────────────────────────

@app.get("/", response_class=HTMLResponse)
async def dashboard() -> HTMLResponse:
    html_path = _STATIC_DIR / "dashboard.html"
    if html_path.exists():
        return HTMLResponse(html_path.read_text(encoding="utf-8"))
    return HTMLResponse("<h1>Dashboard not found</h1><p>Build the static assets first.</p>")
