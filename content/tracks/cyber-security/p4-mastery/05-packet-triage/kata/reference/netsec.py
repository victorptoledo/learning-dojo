"""Packet triage: read a capture, apply firewall rules and flag reconnaissance. See README.md."""

import ipaddress
import struct
from dataclasses import dataclass

TCP_FLAGS = [(0x02, "S"), (0x10, "A"), (0x01, "F"), (0x04, "R"), (0x08, "P"), (0x20, "U")]


@dataclass(frozen=True)
class Packet:
    ts: float
    src: str
    dst: str
    proto: str
    sport: int | None = None
    dport: int | None = None
    flags: str = ""
    icmp_type: int | None = None


@dataclass(frozen=True)
class Finding:
    kind: str
    src: str
    dst: str | None
    technique: str
    count: int


def parse_pcap(data: bytes) -> list[Packet]:
    if len(data) < 24:
        raise ValueError("not a pcap file: header too short")
    magic = data[:4]
    if magic == b"\xd4\xc3\xb2\xa1":
        endian = "<"
    elif magic == b"\xa1\xb2\xc3\xd4":
        endian = ">"
    else:
        raise ValueError("not a pcap file: bad magic number")
    linktype = struct.unpack(endian + "I", data[20:24])[0]
    if linktype != 1:
        raise ValueError(f"unsupported link type {linktype}")
    packets = []
    offset = 24
    while offset < len(data):
        if offset + 16 > len(data):
            raise ValueError("truncated record header")
        sec, usec, incl, _orig = struct.unpack(endian + "IIII", data[offset:offset + 16])
        offset += 16
        frame = data[offset:offset + incl]
        if len(frame) < incl:
            raise ValueError("truncated packet")
        offset += incl
        packet = _decode(sec + usec / 1_000_000, frame)
        if packet is not None:
            packets.append(packet)
    return packets


def _decode(ts: float, frame: bytes) -> Packet | None:
    if len(frame) < 14 or frame[12:14] != b"\x08\x00":
        return None  # not IPv4 (ARP, IPv6, ...)
    ip = frame[14:]
    if len(ip) < 20 or ip[0] >> 4 != 4:
        return None
    ihl = (ip[0] & 0x0F) * 4
    proto = ip[9]
    src = str(ipaddress.IPv4Address(ip[12:16]))
    dst = str(ipaddress.IPv4Address(ip[16:20]))
    body = ip[ihl:]
    if proto == 6 and len(body) >= 14:
        sport, dport = struct.unpack("!HH", body[:4])
        bits = body[13]
        flags = "".join(letter for bit, letter in TCP_FLAGS if bits & bit)
        return Packet(ts, src, dst, "tcp", sport, dport, flags)
    if proto == 17 and len(body) >= 4:
        sport, dport = struct.unpack("!HH", body[:4])
        return Packet(ts, src, dst, "udp", sport, dport)
    if proto == 1 and len(body) >= 1:
        return Packet(ts, src, dst, "icmp", icmp_type=body[0])
    return Packet(ts, src, dst, str(proto))


@dataclass(frozen=True)
class _Rule:
    action: str
    proto: str
    src: ipaddress.IPv4Network | None
    dst: ipaddress.IPv4Network | None
    ports: tuple[int, int] | None

    def matches(self, packet: Packet) -> bool:
        if self.proto != "any" and self.proto != packet.proto:
            return False
        if self.src is not None and ipaddress.IPv4Address(packet.src) not in self.src:
            return False
        if self.dst is not None and ipaddress.IPv4Address(packet.dst) not in self.dst:
            return False
        if self.ports is not None:
            if packet.dport is None or not self.ports[0] <= packet.dport <= self.ports[1]:
                return False
        return True


def _network(text: str) -> ipaddress.IPv4Network | None:
    if text == "any":
        return None
    return ipaddress.IPv4Network(text, strict=False)


def _parse_rule(line: str) -> _Rule:
    words = line.split()
    try:
        action, proto, from_word, src, to_word, dst, *rest = words
    except ValueError:
        raise ValueError(f"bad rule: {line!r}") from None
    if action not in ("allow", "deny") or proto not in ("tcp", "udp", "icmp", "any"):
        raise ValueError(f"bad rule: {line!r}")
    if from_word != "from" or to_word != "to":
        raise ValueError(f"bad rule: {line!r}")
    ports = None
    if rest:
        if len(rest) != 2 or rest[0] != "port" or proto not in ("tcp", "udp"):
            raise ValueError(f"bad rule: {line!r}")
        low, _, high = rest[1].partition("-")
        try:
            ports = (int(low), int(high or low))
        except ValueError:
            raise ValueError(f"bad rule: {line!r}") from None
        if not 0 <= ports[0] <= ports[1] <= 65535:
            raise ValueError(f"bad rule: {line!r}")
    try:
        return _Rule(action, proto, _network(src), _network(dst), ports)
    except ValueError:
        raise ValueError(f"bad rule: {line!r}") from None


class Firewall:
    def __init__(self, rules: list[str]):
        self._rules = [
            _parse_rule(line)
            for line in (raw.split("#", 1)[0].strip() for raw in rules)
            if line
        ]

    def decide(self, packet: Packet) -> str:
        for rule in self._rules:
            if rule.matches(packet):
                return rule.action
        return "deny"


def detect(packets: list[Packet], threshold: int = 10) -> list[Finding]:
    scans: dict[tuple[str, str], set[int]] = {}
    ssh: dict[tuple[str, str], int] = {}
    sweeps: dict[str, set[str]] = {}
    for p in packets:
        if p.proto == "tcp" and p.flags == "S":
            scans.setdefault((p.src, p.dst), set()).add(p.dport)
            if p.dport == 22:
                ssh[(p.src, p.dst)] = ssh.get((p.src, p.dst), 0) + 1
        elif p.proto == "icmp" and p.icmp_type == 8:
            sweeps.setdefault(p.src, set()).add(p.dst)
    findings = [
        Finding("port-scan", src, dst, "T1046", len(ports))
        for (src, dst), ports in scans.items()
        if len(ports) >= threshold
    ]
    findings += [
        Finding("ssh-brute-force", src, dst, "T1110", count)
        for (src, dst), count in ssh.items()
        if count >= 5
    ]
    findings += [
        Finding("ping-sweep", src, None, "T1018", len(hosts))
        for src, hosts in sweeps.items()
        if len(hosts) >= threshold
    ]
    return sorted(findings, key=lambda f: (f.kind, f.src, f.dst or ""))
