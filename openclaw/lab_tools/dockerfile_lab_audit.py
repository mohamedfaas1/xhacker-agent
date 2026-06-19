"""Read-only Dockerfile security audit for OpenClaw lab workspaces."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import re
import sys


WORKSPACE_ROOT = Path(__file__).resolve().parents[1] / "workspace"


def _workspace_path(value: str) -> Path:
    path = (WORKSPACE_ROOT / value).resolve()
    if WORKSPACE_ROOT.resolve() not in path.parents and path != WORKSPACE_ROOT.resolve():
        raise ValueError("path must stay inside openclaw/workspace")
    if not path.is_file():
        raise FileNotFoundError(str(path))
    if path.name.lower() != "dockerfile" and not path.name.lower().endswith(".dockerfile"):
        raise ValueError("path must point to a Dockerfile")
    return path


def audit(path_value: str) -> dict[str, object]:
    path = _workspace_path(path_value)
    text = path.read_text(encoding="utf-8", errors="replace")
    findings: list[dict[str, str]] = []
    lines = text.splitlines()
    normalized = [line.strip() for line in lines if line.strip() and not line.strip().startswith("#")]
    lower_text = "\n".join(normalized).lower()

    if any(re.search(r"^from\s+[^@\s:]+:latest\b", line, re.I) for line in normalized):
        findings.append(
            {
                "severity": "medium",
                "rule": "unpinned-latest-base",
                "message": "Avoid ':latest' base images; pin a specific version or digest.",
            }
        )
    if not any(re.search(r"^user\s+(.+)$", line, re.I) for line in normalized):
        findings.append(
            {
                "severity": "high",
                "rule": "missing-nonroot-user",
                "message": "No USER directive found; containers may run as root by default.",
            }
        )
    elif any(re.search(r"^user\s+(root|0)\s*$", line, re.I) for line in normalized):
        findings.append(
            {
                "severity": "high",
                "rule": "root-user",
                "message": "Dockerfile explicitly switches to root.",
            }
        )
    if any(re.search(r"^add\s+", line, re.I) for line in normalized):
        findings.append(
            {
                "severity": "low",
                "rule": "add-instead-of-copy",
                "message": "Prefer COPY over ADD unless archive extraction or remote fetch is required.",
            }
        )
    if "apt-get install" in lower_text and "rm -rf /var/lib/apt/lists" not in lower_text:
        findings.append(
            {
                "severity": "low",
                "rule": "apt-cache-not-cleaned",
                "message": "Clean apt lists in the same layer after package installation.",
            }
        )
    if re.search(r"(curl|wget)[^|\n]*\|\s*(sh|bash)", lower_text):
        findings.append(
            {
                "severity": "high",
                "rule": "remote-script-pipe-shell",
                "message": "Avoid piping remote scripts directly to a shell.",
            }
        )

    return {
        "tool": "openclaw.dockerfile_lab_audit",
        "path": path.relative_to(WORKSPACE_ROOT).as_posix(),
        "findings": findings,
        "finding_count": len(findings),
        "passed": not findings,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Audit a lab Dockerfile without executing it.")
    parser.add_argument("--path", required=True)
    args = parser.parse_args(argv)
    try:
        result = audit(args.path)
    except (OSError, ValueError) as exc:
        print(json.dumps({"ok": False, "error": str(exc)}, sort_keys=True), file=sys.stderr)
        return 2
    print(json.dumps(result, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
