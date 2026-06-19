"""Cybersecurity intent classification and routing for Sara.

Classifies user messages into cybersecurity-relevant intents and
routes them to the appropriate Sara tools.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class IntentResult:
    intent: str
    tool: str
    confidence: float
    requires_tool: bool
    requires_approval: bool
    risk_level: str
    parameters: dict[str, Any]


# Intent patterns: (regex_pattern, intent, tool, risk_level)
INTENT_PATTERNS: list[tuple[str, str, str, str]] = [
    # Status & health
    (r"(?:status|health|حالة|الحالة|system\s*status)", "system_status", "sara.system_status", "low"),
    # File reading
    (r"(?:read|show|cat|عرض|اقرأ|محتوى)\s+(?:file|ملف)", "file_read", "sara.safe_file_read", "medium"),
    # Report generation
    (r"(?:report|generate\s*report|تقرير|اكتب\s*تقرير)", "report_generate", "sara.report_generate", "low"),
    # Threat intelligence
    (r"(?:threat\s*intel|ioc|indicator|مؤشر\s*تهديد|threat\s*feed|enrich)", "threat_intel", "sara.threat_intel_lookup", "medium"),
    (r"(?:virustotal|vt\s+|abuseipdb|otx\s+|shodan\s+)", "threat_intel", "sara.threat_intel_lookup", "medium"),
    # OSINT
    (r"(?:osint|recon|passive\s*scan|استطلاع|subdomain|whois|dns\s*lookup)", "osint", "sara.osint_passive_lookup", "medium"),
    # Archive management
    (r"(?:archive|manifest|imported|أرشيف|quarantine|review\s*candidates)", "archives", "sara.imported_archives", "low"),
    # Repository catalog
    (r"(?:repository|catalog|skill\s*list|tool\s*list|مستودع|submodule)", "repository", "sara.repository_catalog", "low"),
    # LLM routing
    (r"(?:llm|model|kimi|deepseek|gemini|whiterabbit|ai\s*chat|router)", "llm_route", "sara.llm_router", "low"),
    # Lab tools - specific
    (r"(?:sbom|software\s*bill|bill\s*of\s*materials|اعمل\s*sbom)", "lab_sbom", "sara.lab_tool_execute", "high"),
    (r"(?:pcap|packet\s*capture|حلل\s*pcap|network\s*capture)", "lab_pcap", "sara.lab_tool_execute", "high"),
    (r"(?:firewall|جدار\s*ناري|راجع\s*firewall|firewall\s*rules)", "lab_firewall", "sara.lab_tool_execute", "high"),
    (r"(?:dns\s*sinkhole|sinkhole\s*scan|dns\s*blocklist)", "lab_dns_sinkhole", "sara.lab_tool_execute", "high"),
    (r"(?:http\s*headers|security\s*headers|header\s*scan)", "lab_headers", "sara.lab_tool_execute", "high"),
    (r"(?:dockerfile|docker\s*audit|docker\s*security)", "lab_docker", "sara.lab_tool_execute", "high"),
    (r"(?:cis\s*benchmark|linux\s*hardening|hardening\s*audit)", "lab_cis", "sara.lab_tool_execute", "high"),
    (r"(?:tls|ssl\s*cert|certificate\s*monitor)", "lab_tls", "sara.lab_tool_execute", "high"),
    (r"(?:waf|web\s*application\s*firewall|access\s*log)", "lab_waf", "sara.lab_tool_execute", "high"),
    (r"(?:supply\s*chain|dependency\s*check|supply\s*chain\s*audit)", "lab_supply_chain", "sara.lab_tool_execute", "high"),
    (r"(?:cloud\s*compliance|cloud\s*config|iac\s*audit|terraform\s*audit)", "lab_cloud", "sara.lab_tool_execute", "high"),
    (r"(?:asset\s*inventory|asset\s*scan|مسح\s*الأصول)", "lab_asset", "sara.lab_tool_execute", "high"),
    (r"(?:yara|yara\s*rule|yara\s*scan)", "lab_yara", "sara.lab_tool_execute", "high"),
    (r"(?:jwt|json\s*web\s*token|token\s*audit)", "lab_jwt", "sara.lab_tool_execute", "high"),
    (r"(?:password\s*policy|password\s*audit|سياسة\s*كلمات)", "lab_password", "sara.lab_tool_execute", "high"),
    (r"(?:log\s*anomaly|anomaly\s*detect|سجلات\s*شاذة)", "lab_anomaly", "sara.lab_tool_execute", "high"),
    (r"(?:cve|vulnerability|ثغرة|ثغرات)", "lab_cve", "sara.lab_tool_execute", "high"),
    (r"(?:malware\s*hash|ioc\s*check|hash\s*check)", "lab_malware", "sara.lab_tool_execute", "high"),
    # Vulnerability assessment
    (r"(?:vuln\s*assess|pentest\s*report|security\s*assessment|تقييم\s*أمني)", "vuln_assessment", "sara.report_generate", "medium"),
    # Incident response
    (r"(?:incident|breach|تحقيق|forensic|حادث\s*أمني|ir\s*plan)", "incident_response", "sara.report_generate", "medium"),
    # n8n workflow
    (r"(?:n8n|workflow\s*trigger|webhook)", "n8n_trigger", "sara.n8n_workflow_trigger", "high"),
]

# Lab tool alias mapping
LAB_ALIASES: dict[str, str] = {
    "lab_sbom": "openclaw.sbom_lab_generator",
    "lab_pcap": "openclaw.network_pcap_lab_analyzer",
    "lab_firewall": "openclaw.firewall_rule_lab_analyzer",
    "lab_dns_sinkhole": "openclaw.dns_sinkhole_lab_analyzer",
    "lab_headers": "openclaw.http_headers_lab_scanner",
    "lab_docker": "openclaw.dockerfile_lab_audit",
    "lab_cis": "openclaw.linux_cis_snapshot_lab_audit",
    "lab_tls": "openclaw.tls_certificate_lab_monitor",
    "lab_waf": "openclaw.waf_log_lab_analyzer",
    "lab_supply_chain": "openclaw.supply_chain_lab_analyzer",
    "lab_cloud": "openclaw.cloud_compliance_config_checker",
    "lab_asset": "openclaw.asset_inventory_lab_scan",
    "lab_yara": "openclaw.yara_rule_lab_scanner",
    "lab_jwt": "openclaw.jwt_token_lab_analyzer",
    "lab_password": "openclaw.password_policy_lab_auditor",
    "lab_anomaly": "openclaw.log_anomaly_lab_detector",
    "lab_cve": "openclaw.cve_reference_lab_lookup",
    "lab_malware": "openclaw.malware_hash_lab_checker",
}


def classify(message: str) -> IntentResult:
    """Classify a user message into a cybersecurity intent."""
    text = message.strip().lower()
    if not text:
        return IntentResult(
            intent="unknown", tool="", confidence=0.0,
            requires_tool=False, requires_approval=False,
            risk_level="low", parameters={},
        )

    best_match: IntentResult | None = None
    best_score = 0.0

    for pattern, intent, tool, risk in INTENT_PATTERNS:
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            score = len(match.group()) / max(len(text), 1)
            score = min(score * 3, 0.95)  # Boost but cap
            if score > best_score:
                best_score = score
                params: dict[str, Any] = {}
                if intent in LAB_ALIASES:
                    params["lab_tool_id"] = LAB_ALIASES[intent]
                best_match = IntentResult(
                    intent=intent, tool=tool, confidence=round(best_score, 3),
                    requires_tool=True,
                    requires_approval=risk in {"medium", "high"},
                    risk_level=risk, parameters=params,
                )

    if best_match:
        return best_match

    # Fallback: general cybersecurity reasoning (no tool needed)
    security_keywords = {"security", "أمن", "أمان", "hack", "attack", "defense",
                         "حماية", "تأمين", "encrypt", "decrypt", "scan", "audit"}
    if any(kw in text for kw in security_keywords):
        return IntentResult(
            intent="security_reasoning", tool="", confidence=0.5,
            requires_tool=False, requires_approval=False,
            risk_level="low", parameters={},
        )

    return IntentResult(
        intent="general", tool="", confidence=0.3,
        requires_tool=False, requires_approval=False,
        risk_level="low", parameters={},
    )


def resolve_lab_alias(intent: str) -> str | None:
    """Resolve an intent to its lab tool ID."""
    return LAB_ALIASES.get(intent)
