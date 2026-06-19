"""Read-only Linux hardening snapshot audit for OpenClaw lab workspaces.

The tool audits a lab root filesystem snapshot stored under openclaw/workspace.
It does not inspect or modify the live host.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import re
import stat
import sys


WORKSPACE_ROOT = Path(__file__).resolve().parents[1] / "workspace"


def _workspace_dir(value: str) -> Path:
    path = (WORKSPACE_ROOT / value).resolve()
    if WORKSPACE_ROOT.resolve() not in path.parents and path != WORKSPACE_ROOT.resolve():
        raise ValueError("root must stay inside openclaw/workspace")
    if not path.is_dir():
        raise FileNotFoundError(str(path))
    return path


def _read(path: Path) -> str:
    if not path.is_file():
        return ""
    return path.read_text(encoding="utf-8", errors="replace")


def _config_value(text: str, key: str) -> str:
    pattern = re.compile(rf"^\s*{re.escape(key)}\s+(.+?)\s*$", re.I | re.M)
    match = pattern.search(text)
    return match.group(1).strip() if match else ""


def audit(root_value: str) -> dict[str, object]:
    root = _workspace_dir(root_value)
    findings: list[dict[str, str]] = []

    passwd = _read(root / "etc/passwd")
    if "root:x:0:0:" not in passwd and "root:*:0:0:" not in passwd:
        findings.append(
            {
                "severity": "medium",
                "rule": "missing-root-passwd-entry",
                "message": "Snapshot /etc/passwd does not contain the expected root account entry.",
            }
        )

    shadow = root / "etc/shadow"
    if shadow.exists():
        mode = stat.S_IMODE(shadow.stat().st_mode)
        if mode & 0o077:
            findings.append(
                {
                    "severity": "high",
                    "rule": "shadow-world-readable",
                    "message": "Snapshot /etc/shadow is readable by group or others.",
                }
            )
    else:
        findings.append(
            {
                "severity": "low",
                "rule": "shadow-missing",
                "message": "Snapshot does not include /etc/shadow; password hardening could not be checked.",
            }
        )

    sshd = _read(root / "etc/ssh/sshd_config")
    if sshd:
        if _config_value(sshd, "PermitRootLogin").lower() not in {"no", "prohibit-password"}:
            findings.append(
                {
                    "severity": "high",
                    "rule": "ssh-root-login-not-disabled",
                    "message": "PermitRootLogin is not disabled in the snapshot sshd_config.",
                }
            )
        if _config_value(sshd, "PasswordAuthentication").lower() != "no":
            findings.append(
                {
                    "severity": "medium",
                    "rule": "ssh-password-auth-enabled",
                    "message": "PasswordAuthentication is not disabled in the snapshot sshd_config.",
                }
            )

    sysctl_text = "\n".join(
        [
            _read(root / "etc/sysctl.conf"),
            *[_read(path) for path in sorted((root / "etc/sysctl.d").glob("*.conf")) if path.is_file()],
        ]
    )
    if "net.ipv4.ip_forward=0" not in sysctl_text.replace(" ", ""):
        findings.append(
            {
                "severity": "low",
                "rule": "ip-forwarding-not-disabled",
                "message": "Snapshot sysctl config does not explicitly disable IPv4 forwarding.",
            }
        )
    if "kernel.randomize_va_space=2" not in sysctl_text.replace(" ", ""):
        findings.append(
            {
                "severity": "medium",
                "rule": "aslr-not-enforced",
                "message": "Snapshot sysctl config does not explicitly enforce ASLR.",
            }
        )

    audit_rules = root / "etc/audit/rules.d"
    if not audit_rules.exists() or not any(audit_rules.glob("*.rules")):
        findings.append(
            {
                "severity": "low",
                "rule": "audit-rules-missing",
                "message": "Snapshot does not include auditd rules under /etc/audit/rules.d.",
            }
        )

    return {
        "tool": "openclaw.linux_cis_snapshot_lab_audit",
        "root": root.relative_to(WORKSPACE_ROOT).as_posix(),
        "findings": findings,
        "finding_count": len(findings),
        "passed": not findings,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Audit a Linux rootfs snapshot inside the OpenClaw lab workspace.")
    parser.add_argument("--root", required=True)
    args = parser.parse_args(argv)
    try:
        result = audit(args.root)
    except (OSError, ValueError) as exc:
        print(json.dumps({"ok": False, "error": str(exc)}, sort_keys=True), file=sys.stderr)
        return 2
    print(json.dumps(result, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
