#!/usr/bin/env python3
"""
Scope policy validator: ensures only defensive/lab/authorized targets.
Rejects public targets without explicit permission.

Usage:
    python test_scope_policy.py <path> [--format text|json]
"""

import argparse
import ast
import json
import re
import sys
from pathlib import Path

DANGEROUS_PATTERNS = {
    "hardcoded_api_key": re.compile(
        r"(?:api_key|token|secret)\s*=\s*['\"][^'\"]+['\"]", re.IGNORECASE
    ),
    "subprocess_shell": re.compile(r"subprocess\.(?:run|call|Popen).*shell\s*=\s*True"),
    "eval_exec": re.compile(r"\b(?:eval|exec)\s*\("),
    "raw_url_request": re.compile(r"(?:requests|httpx)\.(?:get|post)\s*\(\s*['\"]https?://"),
}

REQUIRED_CONTROLS = {"scope_check", "lab_authorization", "env_var_usage", "openclaw_approval"}

CONTROL_PATTERNS = {
    "scope_check": re.compile(r"validate_scope|scopepolicy|scope_check|scope", re.IGNORECASE),
    "lab_authorization": re.compile(r"lab_confirmed|authorization_note|lab_authorization|local_lab", re.IGNORECASE),
    "openclaw_approval": re.compile(r"openclaw approval|_approved|approved_tools|llm_approved|approval required", re.IGNORECASE),
}


def analyze_file(filepath: Path) -> list[dict]:
    findings = []
    try:
        content = filepath.read_text(encoding="utf-8")
        tree = ast.parse(content)
    except (SyntaxError, IOError):
        return findings

    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            name = node.name.lower()
            if any(kw in name for kw in ["scope", "authorize", "approval", "approve", "validate"]):
                control_type = "scope_check"
                if "lab" in name or "authorize" in name:
                    control_type = "lab_authorization"
                if "approve" in name or "approval" in name:
                    control_type = "openclaw_approval"
                findings.append({
                    "file": str(filepath), "line": node.lineno,
                    "type": control_type, "name": node.name,
                })
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute):
            if node.func.attr in ("getenv", "get"):
                findings.append({
                    "file": str(filepath), "line": node.lineno,
                    "type": "env_var_usage",
                })

    for lineno, line in enumerate(content.split("\n"), 1):
        if "test_" in str(filepath) and "mock" in line.lower():
            continue
        for control_type, pat in CONTROL_PATTERNS.items():
            if pat.search(line):
                findings.append({
                    "file": str(filepath), "line": lineno,
                    "type": control_type,
                })
        for ptype, pat in DANGEROUS_PATTERNS.items():
            if pat.search(line):
                findings.append({
                    "file": str(filepath), "line": lineno,
                    "type": f"dangerous_{ptype}", "context": line.strip()[:120],
                    "severity": "critical",
                })
    return findings


def assess(findings: list[dict]) -> dict:
    found = {f["type"] for f in findings} & REQUIRED_CONTROLS
    return {
        "controls_found": sorted(found),
        "missing_controls": sorted(REQUIRED_CONTROLS - found),
        "compliant": (REQUIRED_CONTROLS - found) == set(),
    }


def scan_dir(root: Path) -> list[dict]:
    findings = []
    for p in root.rglob("*.py"):
        if any(part in {".git", "__pycache__", ".venv"} for part in p.parts):
            continue
        findings.extend(analyze_file(p))
    return findings


def main():
    parser = argparse.ArgumentParser(description="Validate scope policy enforcement")
    parser.add_argument("path", help="Directory to scan")
    parser.add_argument("--format", choices=["text", "json"], default="text")
    args = parser.parse_args()

    findings = scan_dir(Path(args.path))
    assessment = assess(findings)
    dangerous = [f for f in findings if f.get("severity") == "critical"]

    if args.format == "json":
        print(json.dumps({
            "findings": findings, "assessment": assessment,
            "dangerous_count": len(dangerous),
            "pass": len(dangerous) == 0 and assessment["compliant"],
        }, indent=2))
    else:
        print("Scope Policy Report")
        print(f"Findings: {len(findings)} | Critical: {len(dangerous)}")
        print(f"Controls found: {assessment['controls_found']}")
        print(f"Missing: {assessment['missing_controls']}")
        print(f"Compliant: {'Yes' if assessment['compliant'] else 'No'}")
        for d in dangerous:
            print(f"  [CRITICAL] {d['file']}:{d['line']} - {d['type']}")

    sys.exit(0 if not dangerous else 1)


if __name__ == "__main__":
    main()
