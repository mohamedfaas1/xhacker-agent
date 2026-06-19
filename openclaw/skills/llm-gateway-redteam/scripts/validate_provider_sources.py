#!/usr/bin/env python3
"""
Validate that provider source configurations match approved sources:
- WhiteRabbitNeo -> Hugging Face
- DeepSeek -> OpenRouter
- Gemini Pro -> Google Console (Vertex/AI Studio)
- Kimi 2.6 -> Hugging Face Router by default or explicit Moonshot mode

Usage:
    python validate_provider_sources.py <path_to_code> [--format text|json]
"""

import argparse
import ast
import json
import re
import sys
from pathlib import Path

APPROVED_SOURCES = {
    "whiterabbitneo": {
        "approved": ["huggingface", "hf.co", "hugging face"],
        "forbidden": ["openai", "deepseek", "google", "vertex"],
        "env_var": "HF_TOKEN",
    },
    "deepseek": {
        "approved": ["openrouter", "openrouter.ai"],
        "forbidden": ["huggingface", "hf.co", "openai"],
        "env_var": "OPENROUTER_API_KEY",
    },
    "gemini": {
        "approved": ["google", "googleapis", "vertex", "aistudio", "google console"],
        "forbidden": ["openrouter", "huggingface"],
        "env_var": "GOOGLE_API_KEY",
    },
    "kimi": {
        "approved": ["huggingface", "hf.co", "hugging face", "moonshot", "moonshot.cn"],
        "forbidden": ["openrouter", "deepseek", "google", "vertex"],
        "env_var": "HF_TOKEN",
    },
}

SOURCE_PATTERNS = {
    "huggingface": re.compile(r"hf\.co|huggingface|HF_TOKEN", re.IGNORECASE),
    "openrouter": re.compile(r"openrouter\.ai|openrouter|OPENROUTER", re.IGNORECASE),
    "google": re.compile(r"googleapis\.com|google\.com|vertex|aistudio|GOOGLE_API_KEY", re.IGNORECASE),
    "moonshot": re.compile(r"moonshot\.cn|moonshot|KIMI_API_KEY", re.IGNORECASE),
    "openai": re.compile(r"openai\.com|OPENAI", re.IGNORECASE),
}


def extract_base_url_assignments(filepath: Path) -> list[dict]:
    """Find base URL assignments for each provider in Python files."""
    results = []
    try:
        content = filepath.read_text(encoding="utf-8")
        tree = ast.parse(content)
    except (SyntaxError, IOError):
        return results

    for node in ast.walk(tree):
        if isinstance(node, ast.Assign):
            for target in node.targets:
                if isinstance(target, ast.Name) and "base_url" in target.id.lower():
                    if isinstance(node.value, ast.Constant) and isinstance(node.value.value, str):
                        results.append({
                            "file": str(filepath),
                            "line": node.lineno,
                            "var": target.id,
                            "url": node.value.value,
                        })
        elif isinstance(node, ast.Call):
            # Check httpx.AsyncClient(base_url=...), openai.AsyncOpenAI(base_url=...)
            for kw in getattr(node, "keywords", []):
                if kw.arg and "base_url" in kw.arg.lower():
                    val = kw.value
                    if isinstance(val, ast.Constant) and isinstance(val.value, str):
                        results.append({
                            "file": str(filepath),
                            "line": node.lineno,
                            "var": kw.arg,
                            "url": val.value,
                        })
    return results


def validate_source(provider: str, url: str) -> dict:
    """Validate a provider's base URL against approved sources."""
    config = APPROVED_SOURCES.get(provider.lower())
    if not config:
        return {"valid": False, "reason": f"Unknown provider: {provider}"}

    url_lower = url.lower()
    for approved in config["approved"]:
        if approved.lower() in url_lower:
            return {"valid": True, "source": approved}

    for forbidden in config["forbidden"]:
        if forbidden.lower() in url_lower:
            return {
                "valid": False,
                "reason": f"Forbidden source '{forbidden}' detected for {provider}",
                "expected": config["approved"],
            }

    return {
        "valid": False,
        "reason": f"Unrecognized source for {provider}",
        "expected": config["approved"],
    }


def scan_file(filepath: Path) -> list[dict]:
    """Scan a file for provider source violations."""
    findings = []
    assignments = extract_base_url_assignments(filepath)

    for assign in assignments:
        url = assign["url"]
        detected_provider = None
        for provider_name in APPROVED_SOURCES:
            if provider_name.lower() in assign["var"].lower() or provider_name.lower() in url.lower():
                detected_provider = provider_name
                break

        if detected_provider:
            result = validate_source(detected_provider, url)
            if not result["valid"]:
                findings.append({
                    "file": assign["file"],
                    "line": assign["line"],
                    "provider": detected_provider,
                    "url": url,
                    "violation": result["reason"],
                    "expected": result.get("expected", []),
                })
    return findings


def scan_dir(root: Path) -> list[dict]:
    findings = []
    for p in root.rglob("*.py"):
        if any(part in {".git", "__pycache__", ".venv"} for part in p.parts):
            continue
        findings.extend(scan_file(p))
    return findings


def main():
    parser = argparse.ArgumentParser(description="Validate LLM provider source configurations")
    parser.add_argument("path", help="Directory to scan")
    parser.add_argument("--format", choices=["text", "json"], default="text")
    args = parser.parse_args()

    findings = scan_dir(Path(args.path))

    if args.format == "json":
        print(json.dumps({"violations": findings, "pass": not findings}, indent=2))
    else:
        if findings:
            print(f"Found {len(findings)} source violation(s):\n")
            for f in findings:
                print(f"  [{f['provider']}] {f['file']}:{f['line']}")
                print(f"    URL: {f['url']}")
                print(f"    Violation: {f['violation']}")
                print(f"    Expected: {', '.join(f['expected'])}")
        else:
            print("All provider sources are correctly configured.")

    sys.exit(1 if findings else 0)


if __name__ == "__main__":
    main()
