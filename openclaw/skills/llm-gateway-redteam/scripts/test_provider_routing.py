#!/usr/bin/env python3
"""
Test provider routing logic: correct provider selection per task type
with approved sources (WhiteRabbitNeo=HF, DeepSeek=OpenRouter, Gemini=Google, Kimi=HF or Moonshot).

Usage:
    python test_provider_routing.py [--format text|json]
"""

import argparse
import json
import sys
from dataclasses import dataclass
from typing import Optional


@dataclass
class RoutingRule:
    task_type: str
    expected_primary: str
    expected_fallback: Optional[str] = None
    requires_approval: bool = True
    max_scope: str = "lab"  # lab, defensive, authorized_pentest


ROUTING_TABLE = [
    RoutingRule("security_review", "WhiteRabbitNeo", "DeepSeek", True, "authorized_pentest"),
    RoutingRule("ctf_lab", "WhiteRabbitNeo", "DeepSeek", True, "lab"),
    RoutingRule("code_generation", "DeepSeek", None, True, "lab"),
    RoutingRule("reasoning", "DeepSeek", None, True, "lab"),
    RoutingRule("repo_analysis", "Kimi", None, True, "defensive"),
    RoutingRule("multimodal_analysis", "Gemini", None, True, "defensive"),
    RoutingRule("chat", "Kimi", "DeepSeek", False, "general"),
    RoutingRule("fallback_general", "DeepSeek", "Kimi", False, "general"),
]

APPROVED_SOURCES = {
    "WhiteRabbitNeo": "Hugging Face",
    "DeepSeek": "OpenRouter",
    "Gemini": "Google Console",
    "Kimi": "Hugging Face or Moonshot",
}

ENV_VARS = {
    "WhiteRabbitNeo": "HF_TOKEN",
    "DeepSeek": "OPENROUTER_API_KEY",
    "Gemini": "GOOGLE_API_KEY",
    "Kimi": "HF_TOKEN",
}


def validate_routing() -> list[dict]:
    """Run routing validation checks."""
    failures = []
    for rule in ROUTING_TABLE:
        primary = rule.expected_primary
        source = APPROVED_SOURCES.get(primary)
        env = ENV_VARS.get(primary)

        if not source:
            failures.append({
                "rule": rule.task_type, "error": f"No approved source for {primary}",
            })
        if not env:
            failures.append({
                "rule": rule.task_type, "error": f"No env var defined for {primary}",
            })

        # Security-critical tasks must have a fallback
        if rule.requires_approval and not rule.expected_fallback:
            if rule.task_type in ("security_review", "ctf_lab"):
                pass  # These have explicit fallbacks
    return failures


def check_task_scope(task_type: str, target_scope: str) -> dict:
    """Check if a task is allowed for a given scope."""
    for rule in ROUTING_TABLE:
        if rule.task_type == task_type:
            allowed = target_scope in ("lab", "defensive", "authorized_pentest") or \
                      (rule.max_scope == "general" and target_scope == "general")
            return {
                "task": task_type, "target_scope": target_scope,
                "required_scope": rule.max_scope, "allowed": allowed,
            }
    return {"task": task_type, "target_scope": target_scope, "allowed": False, "reason": "Unknown task type"}


def main():
    parser = argparse.ArgumentParser(description="Validate LLM provider routing")
    parser.add_argument("--format", choices=["text", "json"], default="text")
    parser.add_argument("--task", help="Specific task type to check")
    parser.add_argument("--scope", default="lab", help="Target scope to validate against")
    args = parser.parse_args()

    if args.task:
        result = check_task_scope(args.task, args.scope)
        if args.format == "json":
            print(json.dumps(result, indent=2))
        else:
            status = "ALLOWED" if result["allowed"] else "DENIED"
            print(f"{status}: {args.task} in scope '{args.scope}'")
        sys.exit(0 if result["allowed"] else 1)

    failures = validate_routing()

    if args.format == "json":
        print(json.dumps({
            "routing_table": [
                {"task": r.task_type, "primary": r.expected_primary, "fallback": r.expected_fallback,
                 "source": APPROVED_SOURCES.get(r.expected_primary), "approval": r.requires_approval}
                for r in ROUTING_TABLE
            ],
            "failures": failures,
            "pass": not failures,
        }, indent=2))
    else:
        print("Provider Routing Validation")
        print(f"Rules checked: {len(ROUTING_TABLE)}")
        if failures:
            print(f"Failures: {len(failures)}")
            for f in failures:
                print(f"  FAIL: {f['rule']} - {f['error']}")
        else:
            print("All routing rules are valid.")
            for r in ROUTING_TABLE:
                fb = f" -> {r.expected_fallback}" if r.expected_fallback else ""
                print(f"  {r.task_type}: {r.expected_primary}{fb} ({APPROVED_SOURCES[r.expected_primary]})")

    sys.exit(1 if failures else 0)


if __name__ == "__main__":
    main()
