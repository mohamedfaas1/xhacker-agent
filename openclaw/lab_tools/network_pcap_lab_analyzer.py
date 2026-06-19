"""Bounded classic pcap metadata analyzer for OpenClaw lab workspaces."""

from __future__ import annotations

import argparse
from collections import Counter
import ipaddress
import json
from pathlib import Path
import struct
import sys


WORKSPACE_ROOT = Path(__file__).resolve().parents[1] / "workspace"
MAX_PACKETS = 20000
MAX_CAPTURE_BYTES = 25 * 1024 * 1024
PCAPNG_MAGIC = b"\x0a\x0d\x0d\x0a"
PCAP_MAGICS = {
    b"\xd4\xc3\xb2\xa1": "<",
    b"\xa1\xb2\xc3\xd4": ">",
    b"\x4d\x3c\xb2\xa1": "<",
    b"\xa1\xb2\x3c\x4d": ">",
}
PROTOCOL_NAMES = {1: "icmp", 6: "tcp", 17: "udp"}


def _workspace_file(value: str) -> Path:
    path = (WORKSPACE_ROOT / value).resolve()
    if WORKSPACE_ROOT.resolve() not in path.parents and path != WORKSPACE_ROOT.resolve():
        raise ValueError("path must stay inside openclaw/workspace")
    if not path.is_file():
        raise FileNotFoundError(str(path))
    if path.suffix.lower() == ".pcapng":
        raise ValueError("pcapng is not supported by this dependency-free lab analyzer; use classic .pcap")
    if path.stat().st_size > MAX_CAPTURE_BYTES:
        raise ValueError("pcap file is too large for bounded lab analysis")
    return path


def _ipv4(packet: bytes, offset: int) -> dict[str, object] | None:
    if len(packet) < offset + 20:
        return None
    version_ihl = packet[offset]
    version = version_ihl >> 4
    ihl = (version_ihl & 0x0F) * 4
    if version != 4 or ihl < 20 or len(packet) < offset + ihl:
        return None
    proto = packet[offset + 9]
    src = str(ipaddress.IPv4Address(packet[offset + 12 : offset + 16]))
    dst = str(ipaddress.IPv4Address(packet[offset + 16 : offset + 20]))
    ports: tuple[int, int] | None = None
    if proto in {6, 17} and len(packet) >= offset + ihl + 4:
        ports = struct.unpack("!HH", packet[offset + ihl : offset + ihl + 4])
    return {"protocol": PROTOCOL_NAMES.get(proto, str(proto)), "src": src, "dst": dst, "ports": ports}


def analyze(path_value: str) -> dict[str, object]:
    path = _workspace_file(path_value)
    data = path.read_bytes()
    if len(data) < 24:
        raise ValueError("pcap file is too small")
    if data[:4] == PCAPNG_MAGIC:
        raise ValueError("pcapng is not supported by this dependency-free lab analyzer; use classic .pcap")
    endian = PCAP_MAGICS.get(data[:4])
    if endian is None:
        raise ValueError("unsupported pcap magic")

    _version_major, _version_minor, _thiszone, _sigfigs, _snaplen, linktype = struct.unpack(
        f"{endian}HHIIII", data[4:24]
    )
    if linktype != 1:
        raise ValueError(f"unsupported linktype {linktype}; only Ethernet classic pcap is supported")

    packet_count = 0
    parsed_ipv4 = 0
    protocols: Counter[str] = Counter()
    ports: Counter[str] = Counter()
    flows: Counter[str] = Counter()
    truncated = False
    offset = 24
    while offset + 16 <= len(data) and packet_count < MAX_PACKETS:
        _ts_sec, _ts_usec, incl_len, _orig_len = struct.unpack(f"{endian}IIII", data[offset : offset + 16])
        offset += 16
        if incl_len > MAX_CAPTURE_BYTES:
            truncated = True
            break
        if offset + incl_len > len(data):
            truncated = True
            break
        packet = data[offset : offset + incl_len]
        offset += incl_len
        packet_count += 1
        if len(packet) < 14:
            continue
        ethertype = struct.unpack("!H", packet[12:14])[0]
        if ethertype != 0x0800:
            continue
        item = _ipv4(packet, 14)
        if item is None:
            continue
        parsed_ipv4 += 1
        protocol = str(item["protocol"])
        protocols[protocol] += 1
        src = str(item["src"])
        dst = str(item["dst"])
        port_pair = item["ports"]
        if isinstance(port_pair, tuple):
            sport, dport = port_pair
            ports[f"{protocol}/{dport}"] += 1
            flows[f"{src}:{sport}->{dst}:{dport}/{protocol}"] += 1
        else:
            flows[f"{src}->{dst}/{protocol}"] += 1

    if packet_count >= MAX_PACKETS:
        truncated = True

    return {
        "tool": "openclaw.network_pcap_lab_analyzer",
        "path": path.relative_to(WORKSPACE_ROOT).as_posix(),
        "packet_count": packet_count,
        "ipv4_packet_count": parsed_ipv4,
        "protocol_counts": dict(sorted(protocols.items())),
        "top_destination_ports": dict(ports.most_common(20)),
        "top_flows": dict(flows.most_common(20)),
        "payload_extracted": False,
        "truncated": truncated,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Summarize classic pcap metadata without extracting payloads.")
    parser.add_argument("--path", required=True)
    args = parser.parse_args(argv)
    try:
        result = analyze(args.path)
    except (OSError, ValueError, struct.error) as exc:
        print(json.dumps({"ok": False, "error": str(exc)}, sort_keys=True), file=sys.stderr)
        return 2
    print(json.dumps(result, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
