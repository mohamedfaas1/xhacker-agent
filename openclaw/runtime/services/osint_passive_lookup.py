"""sara.osint_passive_lookup - Passive defensive OSINT for public domains.

Uses DNS, WHOIS-like data, and certificate transparency without
active scanning or exploitation.
"""

from __future__ import annotations

import json
import re
import socket
import ssl
from typing import Any
from urllib.error import URLError
from urllib.parse import quote
from urllib.request import Request, urlopen

from openclaw.runtime import audit

BLOCKED_DOMAINS = {"localhost", "local", "internal", "intranet",
                   "corp", "home", "lan", "test"}


def _is_blocked(domain: str) -> bool:
    d = domain.strip().lower().rstrip(".")
    if d in BLOCKED_DOMAINS:
        return True
    parts = d.split(".")
    if len(parts) < 2:
        return True
    if parts[-1] in BLOCKED_DOMAINS:
        return True
    if re.match(r"^\d+\.\d+\.\d+\.\d+$", d):
        return True  # Use threat_intel for IPs
    return False


def _dns_resolve(domain: str) -> dict[str, Any]:
    results: dict[str, Any] = {"a_records": [], "error": None}
    try:
        addrs = socket.getaddrinfo(domain, None, socket.AF_INET, socket.SOCK_STREAM)
        results["a_records"] = list({addr[4][0] for addr in addrs})[:10]
    except (socket.gaierror, OSError) as exc:
        results["error"] = str(exc)
    try:
        addrs6 = socket.getaddrinfo(domain, None, socket.AF_INET6, socket.SOCK_STREAM)
        results["aaaa_records"] = list({addr[4][0] for addr in addrs6})[:10]
    except (socket.gaierror, OSError):
        results["aaaa_records"] = []
    return results


def _cert_info(domain: str) -> dict[str, Any] | None:
    try:
        ctx = ssl.create_default_context()
        with ctx.wrap_socket(socket.socket(), server_hostname=domain) as s:
            s.settimeout(10)
            s.connect((domain, 443))
            cert = s.getpeercert()
            if cert:
                return {
                    "subject": dict(x[0] for x in cert.get("subject", ())),
                    "issuer": dict(x[0] for x in cert.get("issuer", ())),
                    "not_before": cert.get("notBefore"),
                    "not_after": cert.get("notAfter"),
                    "san": [e[1] for e in cert.get("subjectAltName", ())],
                    "serial": cert.get("serialNumber"),
                }
    except (OSError, ssl.SSLError, socket.timeout):
        pass
    return None


def _crtsh_lookup(domain: str) -> list[str]:
    """Certificate transparency log lookup via crt.sh."""
    try:
        url = f"https://crt.sh/?q=%25.{quote(domain)}&output=json"
        req = Request(url, headers={"User-Agent": "Sara-OpenClaw-OSINT/1.0"})
        with urlopen(req, timeout=15) as resp:
            data = json.loads(resp.read().decode())
            names = {entry.get("name_value", "") for entry in data[:100]}
            return sorted(n for n in names if n and not n.startswith("*"))[:50]
    except (URLError, OSError, json.JSONDecodeError, ValueError):
        return []


def execute(*, domain: str, caller: str = "", channel: str = "",
            session: str = "") -> dict[str, Any]:
    domain = domain.strip().lower().rstrip(".")
    if not domain:
        return {"ok": False, "tool": "sara.osint_passive_lookup",
                "error": "domain is required"}
    if _is_blocked(domain):
        aid = audit.record_denial(
            tool="sara.osint_passive_lookup",
            reason="blocked_domain", caller=caller, channel=channel,
        )
        return {"ok": False, "tool": "sara.osint_passive_lookup",
                "error": "domain is blocked (internal/private)", "audit_id": aid}

    dns = _dns_resolve(domain)
    cert = _cert_info(domain)
    ct_names = _crtsh_lookup(domain)

    data: dict[str, Any] = {
        "dns": dns,
        "certificate": cert,
        "ct_subdomains": ct_names,
        "ct_subdomain_count": len(ct_names),
    }

    summary_parts = [f"DNS: {len(dns.get('a_records', []))} A records"]
    if cert:
        summary_parts.append(f"TLS: issued by {cert.get('issuer', {}).get('organizationName', 'unknown')}")
    if ct_names:
        summary_parts.append(f"CT: {len(ct_names)} subdomains found")

    aid = audit.record_event(
        event_type="osint_lookup", tool="sara.osint_passive_lookup",
        caller=caller, channel=channel, decision="allowed",
        metadata={"domain_hash": audit.hash_value(domain)},
    )
    return {"ok": True, "tool": "sara.osint_passive_lookup",
            "domain": domain, "summary": " | ".join(summary_parts),
            "data": data, "audit_id": aid}
