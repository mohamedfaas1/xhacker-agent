"""Read-only firewall rule snapshot analyzer for OpenClaw lab workspaces."""

from __future__ import annotations

import argparse
from collections import Counter
import json
from pathlib import Path
import re
import sys


WORKSPACE_ROOT = Path(__file__).resolve().parents[1] / "workspace"
MAX_LINES = 50000
ADMIN_PORTS = {"22", "3389", "5900", "2375", "2376", "6443", "9200", "9300", "5432", "3306", "27017"}
PUBLIC_CIDR_RE = re.compile(r"\b(?:0\.0\.0\.0/0|::/0|anywhere|from\s+any|source\s+0\.0\.0\.0/0)\b", re.I)
ALLOW_RE = re.compile(r"\b(?:ACCEPT|ALLOW|allow)\b")
PORT_RE = re.compile(r"(?:dpt:|dports?\s+|--dport\s+|port\s+)(\d{1,5})", re.I)


def _workspace_file(value: str) -> Path:
    path = (WORKSPACE_ROOT / value).resolve()
    if WORKSPACE_ROOT.resolve() not in path.parents and path != WORKSPACE_ROOT.resolve():
        raise ValueError("path must stay inside openclaw/workspace")
    if not path.is_file():
        raise FileNotFoundError(str(path))
    return path


def _extract_ports(line: str) -> list[str]:
    ports = PORT_RE.findall(line)
    if not ports:
        simple = re.search(r"\b(tcp|udp)\s+ALLOW\s+Anywhere\s+(\d{1,5})\b", line, re.I)
        if simple:
            ports.append(simple.group(2))
    return [port for port in ports if port.isdigit() and 0 < int(port) <= 65535]


def analyze(path_value: str) -> dict[str, object]:
    path = _workspace_file(path_value)
    findings: list[dict[str, str]] = []
    counters: Counter[str] = Counter()
    exposed_admin_ports: set[str] = set()
    line_count = 0
    truncated = False

    with path.open("r", encoding="utf-8", errors="replace") as handle:
        for raw_line in handle:
            line_count += 1
            if line_count > MAX_LINES:
                truncated = True
                break
            line = raw_line.strip()
            lowered = line.lower()
            if not line or line.startswith("#"):
                continue
            if "policy accept" in lowered or "default: allow" in lowered or "default allow incoming" in lowered:
                counters["default_accept"] += 1
                findings.append(
                    {
                        "severity": "high",
                        "rule": "default-allow-policy",
                        "message": f"Default inbound policy appears permissive on line {line_count}.",
                    }
                )
            if ALLOW_RE.search(line) and PUBLIC_CIDR_RE.search(line):
                counters["public_allow"] += 1
                ports = _extract_ports(line)
                if ports:
                    counters["public_allow_with_port"] += 1
                for port in ports:
                    if port in ADMIN_PORTS:
                        exposed_admin_ports.add(port)
                        findings.append(
                            {
                                "severity": "high",
                                "rule": "public-admin-port",
                                "message": f"Admin or sensitive port {port} appears allowed from public sources on line {line_count}.",
                            }
                        )
                if not ports:
                    findings.append(
                        {
                            "severity": "medium",
                            "rule": "broad-public-allow",
                            "message": f"Broad public allow rule found on line {line_count}.",
                        }
                    )

    return {
        "tool": "openclaw.firewall_rule_lab_analyzer",
        "path": path.relative_to(WORKSPACE_ROOT).as_posix(),
        "line_count": min(line_count, MAX_LINES),
        "rule_counts": dict(sorted(counters.items())),
        "exposed_admin_ports": sorted(exposed_admin_ports, key=int),
        "findings": findings[:200],
        "finding_count": len(findings),
        "passed": not findings,
        "truncated": truncated,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Analyze lab firewall snapshots without changing host firewall state.")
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
