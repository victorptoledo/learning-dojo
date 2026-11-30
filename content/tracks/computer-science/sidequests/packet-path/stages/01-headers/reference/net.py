"""The path of a packet: IPv4 headers, routing, TCP reassembly and NAT. See README.md."""

import ipaddress
import struct
from dataclasses import dataclass

# --- stage 1: IPv4 headers -------------------------------------------------------------------


@dataclass(frozen=True)
class IPv4:
    src: str
    dst: str
    protocol: int
    ttl: int
    payload: bytes
    identification: int = 0


def checksum(data):
    if len(data) % 2:
        data = data + b"\0"
    total = sum(struct.unpack(f"!{len(data) // 2}H", data))
    while total > 0xFFFF:
        total = (total & 0xFFFF) + (total >> 16)
    return ~total & 0xFFFF


def parse_ipv4(packet):
    if len(packet) < 20:
        raise ValueError("too short")
    if packet[0] >> 4 != 4:
        raise ValueError("not IPv4")
    header_length = (packet[0] & 0x0F) * 4
    if header_length < 20 or header_length > len(packet):
        raise ValueError("bad header length")
    total_length = struct.unpack("!H", packet[2:4])[0]
    if total_length < header_length or total_length > len(packet):
        raise ValueError("bad total length")
    if checksum(packet[:header_length]) != 0:
        raise ValueError("bad checksum")
    return IPv4(
        src=str(ipaddress.IPv4Address(packet[12:16])),
        dst=str(ipaddress.IPv4Address(packet[16:20])),
        protocol=packet[9],
        ttl=packet[8],
        payload=bytes(packet[header_length:total_length]),
        identification=struct.unpack("!H", packet[4:6])[0],
    )


def build_ipv4(packet):
    header = struct.pack(
        "!BBHHHBBH4s4s",
        0x45,
        0,
        20 + len(packet.payload),
        packet.identification,
        0,
        packet.ttl,
        packet.protocol,
        0,
        ipaddress.IPv4Address(packet.src).packed,
        ipaddress.IPv4Address(packet.dst).packed,
    )
    header = header[:10] + struct.pack("!H", checksum(header)) + header[12:]
    return header + packet.payload
