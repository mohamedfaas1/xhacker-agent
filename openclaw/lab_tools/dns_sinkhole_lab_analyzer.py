"""Read-only DNS sinkhole configuration analyzer for OpenClaw lab workspaces."""

from __future__ import annotations

import argparse
from collections import Counter
import json
from pathlib import Path
import re
import sys


WORKSPACE_ROOT = Path(__file__).resolve().parents[1] / "workspace"
MAX_LINES = 20000
SINKHOLE_IPS = {"0.0.0.0", "127.0.0.1", "::", "::1"}
DOMAIN_RE = re.compile(r"^(?=.{1,253}$)(?:\*\.)?(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.)+[a-z]{2,63}$", re.I)
DNSMASQ_ADDRESS_RE = re.compile(r"^address=/([^/]+)/([^/#\s]+)")


def _workspace_file(value: str) -> Path:
    path = (WORKSPACE_ROOT / value).resolve()
    if WORKSPACE_ROOT.resolve() not in path.parents and path != WORKSPACE_ROOT.resolve():
        raise ValueError("path must stay inside openclaw/workspace")
    if not path.is_file():
        raise FileNotFoundError(str(path))
    return path


def _normalize_domain(value: str) -> str:
    return value.strip().lower().rstrip(".")


def _parse_line(line: str) -> tuple[str, str, str] | None:
    stripped = line.strip()
    if not stripped or stripped.startswith("#"):
        return None

    dnsmasq = DNSMASQ_ADDRESS_RE.match(stripped)
    if dnsmasq:
        domain = _normalize_domain(dnsmasq.group(1))
        target = dnsmasq.group(2).strip().lower()
        if DOMAIN_RE.match(domain):
            return domain, target, "dnsmasq-address"

    parts = stripped.split()
    if len(parts) >= 2 and parts[0].lower() in SINKHOLE_IPS:
        results = []
        for candidate in parts[1:]:
            domain = _normalize_domain(candidate)
            if DOMAIN_RE.match(domain):
                results.append((domain, parts[0].lower(), "hosts-entry"))
        return results[0] if results else None

    if stripped.lower().startswith(("allow ", "allowlist ")):
        parts = stripped.split(maxsplit=1)
        if len(parts) == 2:
            domain = _normalize_domain(parts[1])
            if DOMAIN_RE.match(domain):
                return domain, "allow", "allowlist"

    return None


def analyze(path_value: str) -> dict[str, object]:
    path = _workspace_file(path_value)
    sinkholes: dict[str, dict[str, str]] = {}
    allowlisted: set[str] = set()
    entry_types: Counter[str] = Counter()
    line_count = 0
    truncated = False

    with path.open("r", encoding="utf-8", errors="replace") as handle:
        for raw_line in handle:
            line_count += 1
            if line_count > MAX_LINES:
                truncated = True
                break
            parsed = _parse_line(raw_line)
            if parsed is None:
                continue
            domain, target, entry_type = parsed
            entry_types[entry_type] += 1
            if entry_type == "allowlist":
                allowlisted.add(domain)
            elif target in SINKHOLE_IPS:
                sinkholes[domain] = {"target": target, "entry_type": entry_type}

    findings: list[dict[str, str]] = []
    wildcard_domains = sorted(domain for domain in sinkholes if domain.startswith("*."))
    for domain in wildcard_domains[:50]:
        findings.append(
            {
                "severity": "low",
                "rule": "wildcard-sinkhole-entry",
                "message": f"Wildcard sinkhole entry may overmatch lab traffic: {domain}",
            }
        )

    collisions = sorted(set(sinkholes) & allowlisted)
    for domain in collisions[:50]:
        findings.append(
            {
                "severity": "medium",
                "rule": "allowlist-sinkhole-collision",
                "message": f"Domain appears in both sinkhole and allowlist entries: {domain}",
            }
        )

    if not sinkholes:
        findings.append(
            {
                "severity": "info",
                "rule": "no-sinkhole-entries",
                "message": "No localhost or null-route sinkhole entries were found.",
            }
        )

    return {
        "tool": "openclaw.dns_sinkhole_lab_analyzer",
        "path": path.relative_to(WORKSPACE_ROOT).as_posix(),
        "line_count": min(line_count, MAX_LINES),
        "sinkhole_count": len(sinkholes),
        "allowlist_count": len(allowlisted),
        "entry_type_counts": dict(sorted(entry_types.items())),
        "wildcard_sinkholes": wildcard_domains[:50],
        "findings": findings,
        "finding_count": len(findings),
        "truncated": truncated,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Analyze lab DNS sinkhole config without changing DNS.")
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
