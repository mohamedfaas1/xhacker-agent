"""Tool base protocol."""

from __future__ import annotations

from typing import Any, Dict, Protocol, runtime_checkable


@runtime_checkable
class Tool(Protocol):
    name: str
    description: str

    async def run(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        ...
