"""Read-only WAF/HTTP access-log analyzer for OpenClaw lab workspaces."""

from __future__ import annotations

import argparse
from collections import Counter
import json
from pathlib import Path
import re
import sys


WORKSPACE_ROOT = Path(__file__).resolve().parents[1] / "workspace"
STATUS_RE = re.compile(r"\s([1-5][0-9]{2})\s")
SIGNATURES = {
    "sql_injection_probe": re.compile(r"(\bunion\b|\bselect\b|%27|'\s*or\s*'1)", re.I),
    "xss_probe": re.compile(r"(<script|%3cscript|javascript:|onerror=)", re.I),
    "path_traversal_probe": re.compile(r"(\.\./|%2e%2e%2f|/etc/passwd)", re.I),
    "shell_probe": re.compile(r"(;|\||%7c)\s*(id|whoami|uname|cat)\b", re.I),
}


def _workspace_path(value: str) -> Path:
    path = (WORKSPACE_ROOT / value).resolve()
    if WORKSPACE_ROOT.resolve() not in path.parents and path != WORKSPACE_ROOT.resolve():
        raise ValueError("path must stay inside openclaw/workspace")
    if not path.is_file():
        raise FileNotFoundError(str(path))
    if path.suffix.lower() not in {".log", ".txt"}:
        raise ValueError("path must point to a .log or .txt lab log file")
    if path.stat().st_size > 2_000_000:
        raise ValueError("lab log file is too large")
    return path


def analyze(path_value: str) -> dict[str, object]:
    path = _workspace_path(path_value)
    text = path.read_text(encoding="utf-8", errors="replace")
    lines = text.splitlines()
    statuses: Counter[str] = Counter()
    signatures: Counter[str] = Counter()
    suspicious_lines: list[dict[str, object]] = []

    for index, line in enumerate(lines, start=1):
        status_match = STATUS_RE.search(line)
        if status_match:
            statuses[status_match.group(1)] += 1
        matched = [name for name, pattern in SIGNATURES.items() if pattern.search(line)]
        for name in matched:
            signatures[name] += 1
        if matched and len(suspicious_lines) < 25:
            suspicious_lines.append({"line": index, "signatures": matched})

    return {
        "tool": "openclaw.waf_log_lab_analyzer",
        "path": path.relative_to(WORKSPACE_ROOT).as_posix(),
        "line_count": len(lines),
        "status_counts": dict(sorted(statuses.items())),
        "signature_counts": dict(sorted(signatures.items())),
        "suspicious_lines": suspicious_lines,
        "finding_count": sum(signatures.values()),
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Analyze a lab WAF/access log without network activity.")
    parser.add_argument("--path", required=True)
    args = parser.parse_args(argv)
    try:
        result = analyze(args.path)
    except (OSError, ValueError) as exc:
        print(json.dumps({"ok": False, "error": str(exc)}, sort_keys=True), file=sys.stderr)
        return 2
    print(json.dumps(result, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
