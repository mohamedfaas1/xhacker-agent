"""sara.threat_intel_lookup - Defensive threat intelligence enrichment.

Enriches indicators (domains, IPs, URLs, hashes) using configured
threat-intel APIs. Only calls APIs when keys are configured.
Never logs or exposes API keys.
"""

from __future__ import annotations

import hashlib
import json
import re
import ssl
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.parse import quote
from urllib.request import Request, urlopen

from openclaw.runtime import audit
from openclaw.runtime.config import has_env

VALID_TYPES = {"domain", "ip", "url", "hash", "email"}
INTERNAL_PATTERNS = re.compile(
    r"^(localhost|127\.\d+\.\d+\.\d+|10\.\d+\.\d+\.\d+|"
    r"192\.168\.\d+\.\d+|172\.(1[6-9]|2\d|3[01])\.\d+\.\d+|"
    r"::1|internal\.local|\.local$)", re.I
)


def _is_internal(indicator: str) -> bool:
    return bool(INTERNAL_PATTERNS.search(indicator.strip()))


def _hash_indicator(indicator: str) -> str:
    return hashlib.sha256(indicator.encode()).hexdigest()[:16]


def _safe_request(url: str, headers: dict[str, str],
                  timeout: int = 15) -> dict[str, Any] | None:
    try:
        ctx = ssl.create_default_context()
        req = Request(url, headers=headers)
        with urlopen(req, timeout=timeout, context=ctx) as resp:
            return json.loads(resp.read().decode())
    except (HTTPError, URLError, OSError, json.JSONDecodeError, ValueError):
        return None


def _vt_lookup(indicator: str, ind_type: str) -> dict[str, Any] | None:
    if not has_env("VT_API_KEY"):
        return None
    import os
    key = os.environ["VT_API_KEY"]
    type_map = {"domain": "domains", "ip": "ip_addresses",
                "url": "urls", "hash": "files"}
    vt_type = type_map.get(ind_type, "domains")
    if ind_type == "url":
        indicator = hashlib.sha256(indicator.encode()).hexdigest()
    url = f"https://www.virustotal.com/api/v3/{vt_type}/{quote(indicator, safe='')}"
    return _safe_request(url, {"x-apikey": key})


def _abuseipdb_lookup(indicator: str) -> dict[str, Any] | None:
    if not has_env("ABUSEIPDB_API_KEY"):
        return None
    import os
    key = os.environ["ABUSEIPDB_API_KEY"]
    url = f"https://api.abuseipdb.com/api/v2/check?ipAddress={quote(indicator)}&maxAgeInDays=90"
    return _safe_request(url, {"Key": key, "Accept": "application/json"})


def _otx_lookup(indicator: str, ind_type: str) -> dict[str, Any] | None:
    if not has_env("OTX_API_KEY"):
        return None
    import os
    key = os.environ["OTX_API_KEY"]
    section_map = {"domain": "domain", "ip": "IPv4", "url": "url", "hash": "file"}
    section = section_map.get(ind_type, "domain")
    url = f"https://otx.alienvault.com/api/v1/indicators/{section}/{quote(indicator, safe='')}/general"
    return _safe_request(url, {"X-OTX-API-KEY": key})


def _shodan_lookup(indicator: str) -> dict[str, Any] | None:
    if not has_env("SHODAN_API_KEY"):
        return None
    import os
    key = os.environ["SHODAN_API_KEY"]
    url = f"https://api.shodan.io/shodan/host/{quote(indicator)}?key={key}"
    return _safe_request(url, {})


def execute(*, indicator: str, indicator_type: str, caller: str = "",
            channel: str = "", session: str = "") -> dict[str, Any]:
    indicator = indicator.strip()
    indicator_type = indicator_type.strip().lower()

    if not indicator:
        return {"ok": False, "tool": "sara.threat_intel_lookup",
                "error": "indicator is required"}
    if indicator_type not in VALID_TYPES:
        return {"ok": False, "tool": "sara.threat_intel_lookup",
                "error": f"indicator_type must be one of: {', '.join(sorted(VALID_TYPES))}"}
    if _is_internal(indicator):
        aid = audit.record_denial(
            tool="sara.threat_intel_lookup",
            reason="internal_indicator_blocked",
            caller=caller, channel=channel,
        )
        return {"ok": False, "tool": "sara.threat_intel_lookup",
                "error": "internal/private indicators are not allowed",
                "audit_id": aid}

    ind_hash = _hash_indicator(indicator)
    sources: dict[str, Any] = {}
    source_names: list[str] = []

    # VirusTotal
    vt = _vt_lookup(indicator, indicator_type)
    if vt is not None:
        sources["virustotal"] = {"available": True, "data_found": bool(vt.get("data"))}
        if vt.get("data", {}).get("attributes"):
            attrs = vt["data"]["attributes"]
            sources["virustotal"]["reputation"] = attrs.get("reputation")
            sources["virustotal"]["last_analysis_stats"] = attrs.get("last_analysis_stats")
        source_names.append("virustotal")
    elif has_env("VT_API_KEY"):
        sources["virustotal"] = {"available": False, "error": "lookup_failed"}

    # AbuseIPDB (IP only)
    if indicator_type == "ip":
        abuse = _abuseipdb_lookup(indicator)
        if abuse is not None:
            data = abuse.get("data", {})
            sources["abuseipdb"] = {
                "available": True,
                "abuse_confidence_score": data.get("abuseConfidenceScore"),
                "total_reports": data.get("totalReports"),
                "country_code": data.get("countryCode"),
            }
            source_names.append("abuseipdb")

    # OTX
    otx = _otx_lookup(indicator, indicator_type)
    if otx is not None:
        sources["otx"] = {
            "available": True,
            "pulse_count": len(otx.get("pulse_info", {}).get("pulses", [])),
        }
        source_names.append("otx")

    # Shodan (IP only)
    if indicator_type == "ip":
        sh = _shodan_lookup(indicator)
        if sh is not None:
            sources["shodan"] = {
                "available": True,
                "ports": sh.get("ports", [])[:20],
                "os": sh.get("os"),
                "org": sh.get("org"),
            }
            source_names.append("shodan")

    aid = audit.record_event(
        event_type="threat_intel_lookup",
        tool="sara.threat_intel_lookup", caller=caller,
        channel=channel, decision="allowed",
        metadata={"indicator_hash": ind_hash,
                   "indicator_type": indicator_type,
                   "sources": source_names},
    )
    return {"ok": True, "tool": "sara.threat_intel_lookup",
            "indicator": indicator, "indicator_type": indicator_type,
            "sources": sources, "audit_id": aid}
