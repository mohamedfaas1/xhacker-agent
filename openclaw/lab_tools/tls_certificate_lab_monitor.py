"""Lab-only TLS endpoint monitor for OpenClaw.

The wrapper connects only to localhost, private IPs, or CTF/lab aliases and
prints JSON. It does not scan public targets or verify external trust chains.
"""

from __future__ import annotations

import argparse
import hashlib
import ipaddress
import json
import socket
import ssl
import sys
from urllib.parse import urlparse


LAB_NAMES = {"localhost", "local_lab", "ctf"}


def _parse_target(value: str) -> tuple[str, int]:
    target = value.strip()
    if "://" in target:
        parsed = urlparse(target)
        host = parsed.hostname or ""
        port = parsed.port or 443
    else:
        if ":" in target and target.count(":") == 1:
            host, port_text = target.rsplit(":", 1)
            port = int(port_text)
        else:
            host, port = target, 443
    if not _is_lab_host(host):
        raise ValueError("target host must be localhost, a private IP, or a lab alias")
    if port < 1 or port > 65535:
        raise ValueError("port must be between 1 and 65535")
    return host, port


def _is_lab_host(host: str) -> bool:
    lowered = host.lower()
    if lowered in LAB_NAMES:
        return True
    try:
        address = ipaddress.ip_address(lowered)
    except ValueError:
        return False
    return address.is_private or address.is_loopback


def inspect_tls(target: str, timeout: float) -> dict[str, object]:
    host, port = _parse_target(target)
    context = ssl.create_default_context()
    context.check_hostname = False
    context.verify_mode = ssl.CERT_NONE
    with socket.create_connection((host, port), timeout=timeout) as sock:
        with context.wrap_socket(sock, server_hostname=host if host not in LAB_NAMES else None) as tls:
            der = tls.getpeercert(binary_form=True) or b""
            cipher = tls.cipher()
            return {
                "tool": "openclaw.tls_certificate_lab_monitor",
                "host": host,
                "port": port,
                "tls_version": tls.version(),
                "cipher": cipher[0] if cipher else "",
                "cert_present": bool(der),
                "cert_sha256": hashlib.sha256(der).hexdigest() if der else "",
                "cert_der_bytes": len(der),
            }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Inspect a lab TLS endpoint without public scanning.")
    parser.add_argument("target")
    parser.add_argument("--timeout", type=float, default=5.0)
    args = parser.parse_args(argv)
    try:
        result = inspect_tls(args.target, args.timeout)
    except (OSError, TimeoutError, ValueError, ssl.SSLError) as exc:
        print(json.dumps({"ok": False, "error": str(exc)}, sort_keys=True), file=sys.stderr)
        return 2
    print(json.dumps(result, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
