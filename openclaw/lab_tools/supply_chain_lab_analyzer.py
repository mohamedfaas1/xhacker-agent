"""Read-only supply-chain posture analyzer for OpenClaw lab workspaces."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import re
import sys


WORKSPACE_ROOT = Path(__file__).resolve().parents[1] / "workspace"
MAX_FILES = 1000
MANIFEST_NAMES = {"package.json", "requirements.txt", "pyproject.toml", "Dockerfile"}
LOCKFILES = {"package-lock.json", "yarn.lock", "pnpm-lock.yaml", "requirements.lock", "poetry.lock", "uv.lock"}
REMOTE_PIPE_RE = re.compile(r"(curl|wget)[^|\n]*\|\s*(sh|bash)", re.I)


def _workspace_path(value: str) -> Path:
    path = (WORKSPACE_ROOT / value).resolve()
    if WORKSPACE_ROOT.resolve() not in path.parents and path != WORKSPACE_ROOT.resolve():
        raise ValueError("path must stay inside openclaw/workspace")
    if not path.exists():
        raise FileNotFoundError(str(path))
    return path


def _iter_files(root: Path) -> list[Path]:
    if root.is_file():
        return [root]
    files: list[Path] = []
    for item in root.rglob("*"):
        if len(files) >= MAX_FILES:
            break
        if item.is_file():
            files.append(item)
    return files


def _finding(severity: str, rule: str, source: Path, message: str) -> dict[str, str]:
    return {
        "severity": severity,
        "rule": rule,
        "source": source.relative_to(WORKSPACE_ROOT).as_posix(),
        "message": message,
    }


def _check_package_json(path: Path, text: str, sibling_names: set[str]) -> list[dict[str, str]]:
    findings: list[dict[str, str]] = []
    data = json.loads(text)
    if not sibling_names & {"package-lock.json", "yarn.lock", "pnpm-lock.yaml"}:
        findings.append(_finding("medium", "node-lockfile-missing", path, "package.json has no sibling npm/yarn/pnpm lockfile."))
    scripts = data.get("scripts", {})
    if isinstance(scripts, dict):
        for name, command in scripts.items():
            command_text = str(command)
            if name in {"preinstall", "install", "postinstall", "prepare"}:
                findings.append(_finding("medium", "install-lifecycle-script", path, f"Lifecycle script '{name}' should be reviewed."))
            if REMOTE_PIPE_RE.search(command_text):
                findings.append(_finding("high", "remote-script-pipe-shell", path, f"Script '{name}' pipes a remote fetch to shell."))
    for section in ("dependencies", "devDependencies", "optionalDependencies"):
        deps = data.get(section, {})
        if isinstance(deps, dict):
            for dep, version in deps.items():
                version_text = str(version)
                if version_text.startswith(("^", "~", "*")) or version_text in {"latest", ""}:
                    findings.append(_finding("low", "floating-node-dependency", path, f"{dep} uses floating version {version_text}."))
    return findings


def _check_requirements(path: Path, text: str, sibling_names: set[str]) -> list[dict[str, str]]:
    findings: list[dict[str, str]] = []
    if "requirements.lock" not in sibling_names:
        findings.append(_finding("low", "python-lockfile-missing", path, "requirements.txt has no sibling requirements.lock."))
    for line in text.splitlines():
        item = line.strip()
        if not item or item.startswith(("#", "-")):
            continue
        if "==" not in item and "===" not in item:
            findings.append(_finding("medium", "unpinned-python-dependency", path, f"Dependency is not exact-pinned: {item}"))
    return findings


def analyze(path_value: str) -> dict[str, object]:
    root = _workspace_path(path_value)
    files = _iter_files(root)
    findings: list[dict[str, str]] = []
    manifest_count = 0
    lockfile_count = 0
    for file_path in files:
        sibling_names = {item.name for item in file_path.parent.iterdir() if item.is_file()}
        if file_path.name in LOCKFILES:
            lockfile_count += 1
        should_check = file_path.name in MANIFEST_NAMES or file_path.name in {".npmrc", ".pypirc"}
        if not should_check:
            continue
        manifest_count += 1
        text = file_path.read_text(encoding="utf-8", errors="replace")
        try:
            if file_path.name == "package.json":
                findings.extend(_check_package_json(file_path, text, sibling_names))
            elif file_path.name == "requirements.txt":
                findings.extend(_check_requirements(file_path, text, sibling_names))
            elif file_path.name == "Dockerfile" and REMOTE_PIPE_RE.search(text):
                findings.append(_finding("high", "docker-remote-script-pipe-shell", file_path, "Dockerfile pipes a remote fetch to shell."))
            elif file_path.name in {".npmrc", ".pypirc"} and re.search(r"strict-ssl\s*=\s*false|verify_ssl\s*=\s*false", text, re.I):
                findings.append(_finding("medium", "package-manager-tls-disabled", file_path, "Package manager TLS verification appears disabled."))
        except json.JSONDecodeError as exc:
            findings.append(_finding("medium", "manifest-parse-error", file_path, str(exc)))

    return {
        "tool": "openclaw.supply_chain_lab_analyzer",
        "path": root.relative_to(WORKSPACE_ROOT).as_posix(),
        "file_count": min(len(files), MAX_FILES),
        "manifest_count": manifest_count,
        "lockfile_count": lockfile_count,
        "findings": findings[:500],
        "finding_count": len(findings),
        "passed": not findings,
        "network_used": False,
        "truncated": len(files) >= MAX_FILES,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Analyze lab supply-chain posture without installing dependencies.")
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
