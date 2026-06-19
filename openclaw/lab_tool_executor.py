"""Approved lab-only tool execution for OpenClaw.

This is deliberately not a raw shell gateway. A tool must be pre-approved in
``openclaw/custody/approved_lab_tools.json`` with a fixed command, lab-only
scope, and review metadata before this module will run it.
"""

from __future__ import annotations

from pathlib import Path
import re
import subprocess
from typing import Any
from urllib.parse import urlparse

from openclaw.runtime_candidate_registry import load_approved_lab_tool


OPENCLAW_ROOT = Path(__file__).resolve().parent
WORKSPACE_ROOT = OPENCLAW_ROOT / "workspace"
LAB_SCOPES = {"local_lab", "localhost", "ctf"}
BLOCKED_CAPABILITIES = {
    "credential_theft",
    "phishing_operation",
    "real_world_persistence",
    "real_world_evasion",
    "ransomware_behavior",
    "malware_deployment",
    "destructive_payloads",
    "unauthorized_public_target_attack",
    "data_exfiltration",
}
LOCAL_TARGETS = {"localhost", "127.0.0.1", "::1", "local_lab", "ctf"}
BLOCKED_COMMANDS = {
    "apt",
    "apt-get",
    "bash",
    "busybox",
    "cargo",
    "curl",
    "cmd",
    "dash",
    "env",
    "fish",
    "go",
    "just",
    "make",
    "npm",
    "npx",
    "pip",
    "pip3",
    "pnpm",
    "poetry",
    "powershell",
    "pwsh",
    "sh",
    "sudo",
    "uv",
    "wget",
    "yarn",
    "zsh",
}
BLOCKED_SCRIPT_NAMES = {
    "bootstrap",
    "bootstrap.sh",
    "install",
    "install.sh",
    "setup",
    "setup.py",
    "setup.sh",
}
PRIVATE_TARGET_RE = re.compile(
    r"^(10\.\d{1,3}\.\d{1,3}\.\d{1,3}|"
    r"172\.(1[6-9]|2\d|3[0-1])\.\d{1,3}\.\d{1,3}|"
    r"192\.168\.\d{1,3}\.\d{1,3})$"
)


def _resolve_workspace_path(value: str) -> Path:
    path = (WORKSPACE_ROOT / value).resolve()
    if WORKSPACE_ROOT.resolve() not in path.parents and path != WORKSPACE_ROOT.resolve():
        raise PermissionError("approved lab tool cwd must stay inside openclaw/workspace")
    return path


def _target_is_lab(target: str) -> bool:
    value = target.strip().lower()
    parsed = urlparse(value)
    if parsed.scheme:
        if parsed.scheme not in {"http", "https"}:
            return False
        value = parsed.hostname or ""
    return value in LOCAL_TARGETS or bool(PRIVATE_TARGET_RE.match(value))


def _validate_approved_tool(tool: dict[str, Any], scope: str, target: str) -> None:
    if scope not in LAB_SCOPES:
        raise PermissionError("dangerous execution is lab-only; use local_lab, localhost, or ctf")
    if target and not _target_is_lab(target):
        raise PermissionError("target is not a local lab target")

    capabilities = {str(item) for item in tool.get("capabilities", [])}
    blocked = sorted(capabilities & BLOCKED_CAPABILITIES)
    if blocked:
        raise PermissionError(f"approved lab tool declares blocked capabilities: {', '.join(blocked)}")

    allowed_scopes = set(tool.get("allowed_scope", [])) or LAB_SCOPES
    if scope not in allowed_scopes:
        raise PermissionError(f"tool is not approved for scope: {scope}")

    if tool.get("execution_allowed") is not True:
        raise PermissionError("tool is registered but execution_allowed is not true")


def _validate_review_metadata(tool: dict[str, Any]) -> None:
    review = tool.get("review", {})
    required = ("code_review", "dependency_review", "license_review", "safety_review", "sandbox_test")
    if not isinstance(review, dict) or not all(review.get(item) is True for item in required):
        raise PermissionError("approved lab tool requires complete review metadata")


def _validate_submodule_source(tool: dict[str, Any], cwd: Path) -> None:
    source_type = str(tool.get("source_type", "openclaw_wrapper") or "openclaw_wrapper")
    if source_type != "submodule":
        return
    _validate_review_metadata(tool)
    source_repo = str(tool.get("source_repo", "")).strip()
    source_path = str(tool.get("source_path", "")).strip()
    if not source_repo or not source_path:
        raise PermissionError("direct submodule tools require source_repo and source_path metadata")
    source_root = _resolve_workspace_path(source_path)
    if not source_root.exists() or not source_root.is_dir():
        raise FileNotFoundError(str(source_root))
    if source_root != cwd and source_root not in cwd.parents:
        raise PermissionError("direct submodule tool cwd must stay inside source_path")


def _validate_args(args: list[str], allowed_arg_patterns: list[str]) -> list[str]:
    if len(args) > 20:
        raise ValueError("too many lab tool arguments")
    patterns = [re.compile(pattern) for pattern in allowed_arg_patterns]
    validated: list[str] = []
    for arg in args:
        if len(arg) > 300:
            raise ValueError("lab tool argument is too long")
        if any(token in arg for token in ("\x00", "\n", "\r")):
            raise ValueError("lab tool arguments must be single-line strings")
        if patterns and not any(pattern.fullmatch(arg) for pattern in patterns):
            raise PermissionError(f"argument is not allowed by approved tool policy: {arg}")
        validated.append(arg)
    return validated


def _validate_command(command: list[str]) -> list[str]:
    if not command or not all(isinstance(item, str) for item in command):
        raise ValueError("approved lab tool command must be a non-empty string list")
    for item in command:
        if not item or len(item) > 300:
            raise ValueError("approved lab tool command entries must be bounded strings")
        if any(token in item for token in ("\x00", "\n", "\r")):
            raise ValueError("approved lab tool command entries must be single-line strings")
    executable = Path(command[0]).name.lower()
    if executable in BLOCKED_COMMANDS:
        raise PermissionError(f"approved lab tool command is blocked: {executable}")
    for item in command:
        script_name = Path(item).name.lower()
        if script_name in BLOCKED_SCRIPT_NAMES:
            raise PermissionError(f"approved lab tool command references blocked setup script: {script_name}")
    if executable.startswith("python") and len(command) > 1 and command[1] in {"-c", "-m"}:
        raise PermissionError("approved Python lab tools must run a reviewed script, not -c or -m")
    return list(command)


def execute_approved_lab_tool(
    *,
    tool_id: str,
    scope: str,
    target: str,
    args: list[str],
    lab_confirmed: bool,
    authorization_note: str,
) -> dict[str, Any]:
    if not lab_confirmed:
        raise PermissionError("lab_confirmed=true is required for lab execution")
    if len(authorization_note.strip()) < 8:
        raise PermissionError("authorization_note must explain the lab authorization")

    tool = load_approved_lab_tool(tool_id)
    if tool is None:
        raise PermissionError("tool is not in approved_lab_tools.json")
    _validate_approved_tool(tool, scope, target)

    runner = str(tool.get("runner", "metadata_only"))
    if runner == "metadata_only":
        return {
            "tool_id": tool_id,
            "scope": scope,
            "target": target,
            "executed": False,
            "reason": "approved tool has metadata_only runner",
        }
    if runner != "subprocess":
        raise PermissionError(f"unsupported approved lab tool runner: {runner}")

    command = tool.get("command", [])
    command = _validate_command(command)
    cwd = _resolve_workspace_path(str(tool.get("cwd", ".")))
    if not cwd.exists() or not cwd.is_dir():
        raise FileNotFoundError(str(cwd))
    _validate_submodule_source(tool, cwd)

    validated_args = _validate_args(args, list(tool.get("allowed_arg_patterns", [])))
    if tool.get("append_target_arg", False):
        validated_args = [target, *validated_args]
    timeout = int(tool.get("timeout_seconds", 30))
    timeout = max(1, min(timeout, 120))
    completed = subprocess.run(
        [*command, *validated_args],
        cwd=str(cwd),
        env={"PATH": "/usr/bin:/bin"},
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        timeout=timeout,
        check=False,
    )
    return {
        "tool_id": tool_id,
        "scope": scope,
        "target": target,
        "executed": True,
        "returncode": completed.returncode,
        "stdout": completed.stdout[-20000:],
        "stderr": completed.stderr[-20000:],
    }
