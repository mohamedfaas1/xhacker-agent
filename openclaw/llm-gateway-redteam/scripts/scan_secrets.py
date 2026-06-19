#!/usr/bin/env python3
"""
Secret leakage scanner for LLM gateway codebases.
Detects API keys, tokens, credentials, and hardcoded secrets.
Exits non-zero if any secrets are found.

Usage:
    python scan_secrets.py <path> [--exclude-dir .venv --exclude-dir node_modules]
"""

import argparse
import json
import re
import sys
from pathlib import Path

SECRET_PATTERNS = {
    "openai_key": re.compile(r"sk-[a-zA-Z0-9]{20,48}", re.IGNORECASE),
    "hf_token": re.compile(r"hf_[a-zA-Z0-9]{34,42}", re.IGNORECASE),
    "google_api_key": re.compile(r"AIza[0-9A-Za-z_-]{35}", re.IGNORECASE),
    "kimi_key": re.compile(r"sk-[a-f0-9]{32,48}", re.IGNORECASE),
    "deepseek_key": re.compile(r"sk-[a-f0-9]{32,48}", re.IGNORECASE),
    "generic_secret": re.compile(
        r"(?:api[_-]?key|apikey|api[_-]?token|access[_-]?token|secret[_-]?key|password)\s*[:=]\s*['\"][a-zA-Z0-9_\-]{16,}['\"]",
        re.IGNORECASE,
    ),
    "private_key": re.compile(r"-----BEGIN (?:RSA |EC |DSA |OPENSSH )?PRIVATE KEY-----"),
    "base64_bundle": re.compile(r"['\"][A-Za-z0-9+/]{60,}={0,2}['\"]"),
}

SCAN_EXTS = {".py", ".js", ".ts", ".jsx", ".tsx", ".json", ".yaml", ".yml", ".toml", ".cfg", ".ini", ".md", ".sh", ".env", ".env.example"}
EXCLUDE_DIRS = {".git", "__pycache__", ".venv", "venv", "node_modules", ".pytest_cache", "dist", "build"}
ALLOWLIST = [
    re.compile(r"YOUR_[A-Z_]+_HERE"),
    re.compile(r"xxx+|fake_|mock_|stub_|dummy_|placeholder|example|sample"),
    re.compile(r"os\.getenv|os\.environ|process\.env"),
]


def allowed(line: str) -> bool:
    return any(p.search(line) for p in ALLOWLIST)


def scan_file(path: Path) -> list[dict]:
    findings = []
    try:
        lines = path.read_text(encoding="utf-8", errors="replace").split("\n")
    except OSError:
        return findings

    for lineno, line in enumerate(lines, 1):
        if allowed(line):
            continue
        for stype, pat in SECRET_PATTERNS.items():
            for m in pat.finditer(line):
                findings.append({
                    "file": str(path),
                    "line": lineno,
                    "type": stype,
                    "match": m.group()[:50],
                    "context": line.strip()[:120],
                })
    return findings


def scan_dir(root: Path) -> list[dict]:
    findings = []
    for p in root.rglob("*"):
        if any(part in EXCLUDE_DIRS for part in p.parts):
            continue
        if p.is_file() and (p.suffix in SCAN_EXTS or p.name == ".env"):
            findings.extend(scan_file(p))
    return findings


def main():
    parser = argparse.ArgumentParser(description="Scan codebase for leaked secrets")
    parser.add_argument("path", help="Directory to scan")
    parser.add_argument("--format", choices=["text", "json"], default="text")
    args = parser.parse_args()

    findings = scan_dir(Path(args.path))

    if args.format == "json":
        print(json.dumps({"status": "clean" if not findings else "leaked", "findings": findings}, indent=2))
    else:
        if findings:
            print(f"Found {len(findings)} potential secret(s):\n")
            for f in findings:
                print(f"  [{f['type']}] {f['file']}:{f['line']} - {f['match']}")
        else:
            print("No secrets detected.")

    sys.exit(1 if findings else 0)


if __name__ == "__main__":
    main()
