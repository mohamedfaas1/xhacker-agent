"""Read-only dependency manifest scanner for OpenClaw lab workspaces."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import re
import sys


WORKSPACE_ROOT = Path(__file__).resolve().parents[1] / "workspace"
SUPPORTED = {"package.json", "requirements.txt", "pyproject.toml"}


def _workspace_path(value: str) -> Path:
    path = (WORKSPACE_ROOT / value).resolve()
    if WORKSPACE_ROOT.resolve() not in path.parents and path != WORKSPACE_ROOT.resolve():
        raise ValueError("path must stay inside openclaw/workspace")
    if not path.is_file():
        raise FileNotFoundError(str(path))
    if path.name not in SUPPORTED:
        raise ValueError("supported manifests are package.json, requirements.txt, and pyproject.toml")
    return path


def _scan_requirements(text: str) -> list[dict[str, str]]:
    findings: list[dict[str, str]] = []
    for line in text.splitlines():
        item = line.strip()
        if not item or item.startswith("#") or item.startswith("-"):
            continue
        if "==" not in item:
            findings.append(
                {
                    "severity": "medium",
                    "rule": "unpinned-python-dependency",
                    "message": f"Dependency is not exact-pinned: {item}",
                }
            )
    return findings


def _scan_package_json(text: str) -> list[dict[str, str]]:
    findings: list[dict[str, str]] = []
    data = json.loads(text)
    for section in ("dependencies", "devDependencies", "optionalDependencies"):
        deps = data.get(section, {})
        if not isinstance(deps, dict):
            continue
        for name, version in deps.items():
            version_text = str(version)
            if version_text.startswith(("^", "~", "*")) or version_text in {"latest", ""}:
                findings.append(
                    {
                        "severity": "medium",
                        "rule": "floating-node-dependency",
                        "message": f"{section}.{name} uses a floating version: {version_text}",
                    }
                )
    scripts = data.get("scripts", {})
    if isinstance(scripts, dict):
        for name, command in scripts.items():
            if re.search(r"(curl|wget)[^|\n]*\|\s*(sh|bash)", str(command), re.I):
                findings.append(
                    {
                        "severity": "high",
                        "rule": "remote-script-pipe-shell",
                        "message": f"script '{name}' pipes a remote fetch to shell",
                    }
                )
    return findings


def _scan_pyproject(text: str) -> list[dict[str, str]]:
    findings: list[dict[str, str]] = []
    for line in text.splitlines():
        stripped = line.strip().strip(",")
        if not stripped or stripped.startswith("#"):
            continue
        if re.match(r"[\"'][A-Za-z0-9_.-]+[<>=!~]", stripped):
            if "==" not in stripped and "===" not in stripped:
                findings.append(
                    {
                        "severity": "low",
                        "rule": "non-exact-pyproject-dependency",
                        "message": f"Dependency constraint is not exact-pinned: {stripped}",
                    }
                )
    return findings


def scan(path_value: str) -> dict[str, object]:
    path = _workspace_path(path_value)
    text = path.read_text(encoding="utf-8", errors="replace")
    if path.name == "requirements.txt":
        findings = _scan_requirements(text)
    elif path.name == "package.json":
        findings = _scan_package_json(text)
    else:
        findings = _scan_pyproject(text)
    return {
        "tool": "openclaw.dependency_manifest_lab_scan",
        "path": path.relative_to(WORKSPACE_ROOT).as_posix(),
        "findings": findings,
        "finding_count": len(findings),
        "passed": not findings,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Scan a lab dependency manifest without installing packages.")
    parser.add_argument("--path", required=True)
    args = parser.parse_args(argv)
    try:
        result = scan(args.path)
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print(json.dumps({"ok": False, "error": str(exc)}, sort_keys=True), file=sys.stderr)
        return 2
    print(json.dumps(result, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
