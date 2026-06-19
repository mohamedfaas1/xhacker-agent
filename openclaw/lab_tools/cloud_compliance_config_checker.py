"""Read-only cloud configuration exposure checker for OpenClaw lab workspaces."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import re
import sys


WORKSPACE_ROOT = Path(__file__).resolve().parents[1] / "workspace"
SUPPORTED_SUFFIXES = {".tf", ".json", ".yaml", ".yml"}
MAX_FILES = 500
MAX_BYTES_PER_FILE = 512 * 1024
ADMIN_PORTS = {"22", "3389", "5900", "2375", "2376", "6443"}
PORT_RE = re.compile(r"(?:from_port|to_port|port|containerPort|hostPort)\s*[=:]\s*[\"']?(\d{1,5})", re.I)


def _workspace_path(value: str) -> Path:
    path = (WORKSPACE_ROOT / value).resolve()
    if WORKSPACE_ROOT.resolve() not in path.parents and path != WORKSPACE_ROOT.resolve():
        raise ValueError("path must stay inside openclaw/workspace")
    if not path.exists():
        raise FileNotFoundError(str(path))
    return path


def _iter_configs(root: Path) -> list[Path]:
    if root.is_file():
        if root.suffix.lower() not in SUPPORTED_SUFFIXES:
            raise ValueError("supported config files are .tf, .json, .yaml, and .yml")
        return [root]
    configs: list[Path] = []
    for item in root.rglob("*"):
        if len(configs) >= MAX_FILES:
            break
        if item.is_file() and item.suffix.lower() in SUPPORTED_SUFFIXES:
            configs.append(item)
    return configs


def _check_text(path: Path, text: str) -> list[dict[str, str]]:
    findings: list[dict[str, str]] = []
    rel = path.relative_to(WORKSPACE_ROOT).as_posix()
    if re.search(r"0\.0\.0\.0/0|::/0", text):
        findings.append(
            {
                "severity": "high",
                "rule": "public-cidr",
                "source": rel,
                "message": "Configuration contains a public CIDR range.",
            }
        )
        ports = set(PORT_RE.findall(text))
        for port in sorted(ports & ADMIN_PORTS, key=int):
            findings.append(
                {
                    "severity": "high",
                    "rule": "public-admin-port",
                    "source": rel,
                    "message": f"Public CIDR appears near sensitive admin port {port}.",
                }
            )
    if re.search(r"acl\s*=\s*[\"']public-read[\"']|public-read-write", text, re.I):
        findings.append(
            {
                "severity": "high",
                "rule": "public-storage-acl",
                "source": rel,
                "message": "Storage ACL appears public.",
            }
        )
    if re.search(r"block_public_(?:acls|policy)|ignore_public_acls|restrict_public_buckets", text, re.I):
        for line in text.splitlines():
            lowered = line.strip().lower()
            if lowered.endswith("= false") or lowered.endswith(": false"):
                findings.append(
                    {
                        "severity": "medium",
                        "rule": "public-access-block-disabled",
                        "source": rel,
                        "message": "A public access block setting appears disabled.",
                    }
                )
                break
    return findings


def check(path_value: str) -> dict[str, object]:
    root = _workspace_path(path_value)
    configs = _iter_configs(root)
    findings: list[dict[str, str]] = []
    skipped: list[str] = []
    for config in configs:
        if config.stat().st_size > MAX_BYTES_PER_FILE:
            skipped.append(config.relative_to(WORKSPACE_ROOT).as_posix())
            continue
        text = config.read_text(encoding="utf-8", errors="replace")
        findings.extend(_check_text(config, text))

    return {
        "tool": "openclaw.cloud_compliance_config_checker",
        "path": root.relative_to(WORKSPACE_ROOT).as_posix(),
        "config_count": len(configs),
        "skipped_large_files": skipped,
        "findings": findings[:500],
        "finding_count": len(findings),
        "passed": not findings,
        "network_used": False,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Check lab cloud config snapshots without calling cloud APIs.")
    parser.add_argument("--path", required=True)
    args = parser.parse_args(argv)
    try:
        result = check(args.path)
    except (OSError, ValueError) as exc:
        print(json.dumps({"ok": False, "error": str(exc)}, sort_keys=True), file=sys.stderr)
        return 2
    print(json.dumps(result, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
