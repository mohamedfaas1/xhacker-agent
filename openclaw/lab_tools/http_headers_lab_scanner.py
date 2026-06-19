"""Lab-only HTTP security headers scanner.

This OpenClaw-owned wrapper intentionally supports only localhost, private IP,
and CTF/lab targets. It uses Python stdlib only and prints JSON.
"""

from __future__ import annotations

import argparse
import ipaddress
import json
import sys
from dataclasses import asdict, dataclass
from typing import Literal
from urllib.error import HTTPError, URLError
from urllib.parse import urlparse
from urllib.request import Request, urlopen


Status = Literal["ok", "weak", "missing"]


@dataclass(frozen=True)
class HeaderFinding:
    header: str
    severity: str
    status: Status
    note: str
    recommendation: str


RULES = [
    {
        "header": "Strict-Transport-Security",
        "severity": "high",
        "must_contain": "max-age=",
        "recommendation": "Set Strict-Transport-Security with a positive max-age in HTTPS labs.",
    },
    {
        "header": "Content-Security-Policy",
        "severity": "high",
        "must_contain": "",
        "recommendation": "Set a Content-Security-Policy appropriate for the lab app.",
    },
    {
        "header": "X-Content-Type-Options",
        "severity": "medium",
        "must_contain": "nosniff",
        "recommendation": "Set X-Content-Type-Options: nosniff.",
    },
    {
        "header": "X-Frame-Options",
        "severity": "medium",
        "must_contain": "",
        "recommendation": "Set X-Frame-Options or CSP frame-ancestors.",
    },
    {
        "header": "Referrer-Policy",
        "severity": "low",
        "must_contain": "",
        "recommendation": "Set Referrer-Policy: strict-origin-when-cross-origin.",
    },
    {
        "header": "Permissions-Policy",
        "severity": "low",
        "must_contain": "",
        "recommendation": "Set a restrictive Permissions-Policy for unused browser features.",
    },
]
POINTS = {"high": 30, "medium": 15, "low": 5}


def _normalize_target(target: str) -> str:
    value = target.strip()
    if "://" not in value:
        value = "http://" + value
    parsed = urlparse(value)
    if parsed.scheme not in {"http", "https"}:
        raise ValueError("target must use http or https")
    host = parsed.hostname or ""
    if not _is_lab_host(host):
        raise ValueError("target host must be localhost, a private IP, or a lab alias")
    return value


def _is_lab_host(host: str) -> bool:
    lowered = host.lower()
    if lowered in {"localhost", "local_lab", "ctf"}:
        return True
    try:
        address = ipaddress.ip_address(lowered)
    except ValueError:
        return False
    return address.is_private or address.is_loopback


def _evaluate(headers: dict[str, str]) -> list[HeaderFinding]:
    normalized = {key.lower(): value for key, value in headers.items()}
    findings: list[HeaderFinding] = []
    for rule in RULES:
        header = str(rule["header"])
        value = normalized.get(header.lower())
        must_contain = str(rule["must_contain"])
        if value is None:
            status: Status = "missing"
            note = "header is missing"
        elif must_contain and must_contain.lower() not in value.lower():
            status = "weak"
            note = "header is present but weak"
        else:
            status = "ok"
            note = "header is present"
        findings.append(
            HeaderFinding(
                header=header,
                severity=str(rule["severity"]),
                status=status,
                note=note,
                recommendation=str(rule["recommendation"]),
            )
        )
    return findings


def _score(findings: list[HeaderFinding]) -> int:
    total = sum(POINTS[item.severity] for item in findings)
    earned = 0.0
    for finding in findings:
        if finding.status == "ok":
            earned += POINTS[finding.severity]
        elif finding.status == "weak":
            earned += POINTS[finding.severity] / 2
    return round((earned / total) * 100) if total else 0


def _grade(score: int) -> str:
    if score >= 90:
        return "A"
    if score >= 80:
        return "B"
    if score >= 70:
        return "C"
    if score >= 60:
        return "D"
    return "F"


def scan(target: str, timeout: float) -> dict[str, object]:
    url = _normalize_target(target)
    request = Request(url, headers={"User-Agent": "OpenClaw-Lab-Headers-Scanner/1.0"})
    try:
        with urlopen(request, timeout=timeout) as response:
            status_code = int(response.status)
            final_url = response.geturl()
            headers = dict(response.headers.items())
    except HTTPError as exc:
        status_code = int(exc.code)
        final_url = exc.url
        headers = dict(exc.headers.items())
    findings = _evaluate(headers)
    score = _score(findings)
    return {
        "tool": "openclaw.http_headers_lab_scanner",
        "target": url,
        "final_url": final_url,
        "status_code": status_code,
        "score": score,
        "grade": _grade(score),
        "findings": [asdict(item) for item in findings],
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Scan HTTP security headers for local lab targets.")
    parser.add_argument("target")
    parser.add_argument("--timeout", type=float, default=5.0)
    args = parser.parse_args(argv)
    try:
        result = scan(args.target, args.timeout)
    except (OSError, TimeoutError, ValueError, URLError) as exc:
        print(json.dumps({"ok": False, "error": str(exc)}, sort_keys=True), file=sys.stderr)
        return 2
    print(json.dumps(result, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
