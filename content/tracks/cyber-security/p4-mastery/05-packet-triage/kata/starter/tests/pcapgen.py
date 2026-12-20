"""Builds classic pcap files in memory, so the tests need no capture tools."""

import ipaddress
import struct

FLAG_BITS = {"F": 0x01, "S": 0x02, "R": 0x04, "P": 0x08, "A": 0x10, "U": 0x20}


def ipv4(src, dst, proto, payload):
    header = struct.pack(
        "!BBHHHBBH4s4s", 0x45, 0, 20 + len(payload), 1, 0, 64, proto, 0,
        ipaddress.IPv4Address(src).packed, ipaddress.IPv4Address(dst).packed,
    )
    return header + payload


def ether(payload, ethertype=0x0800):
    return b"\x00\x11\x22\x33\x44\x55" + b"\x66\x77\x88\x99\xaa\xbb" + struct.pack("!H", ethertype) + payload


def tcp(src, dst, sport, dport, flags="S"):
    bits = sum(FLAG_BITS[f] for f in flags)
    segment = struct.pack("!HHIIBBHHH", sport, dport, 0, 0, 5 << 4, bits, 65535, 0, 0)
    return ether(ipv4(src, dst, 6, segment))


def udp(src, dst, sport, dport):
    return ether(ipv4(src, dst, 17, struct.pack("!HHHH", sport, dport, 8, 0)))


def icmp(src, dst, kind=8):
    return ether(ipv4(src, dst, 1, struct.pack("!BBHHH", kind, 0, 0, 1, 1)))


def arp():
    return ether(b"\x00\x01\x08\x00\x06\x04\x00\x01" + b"\x00" * 20, ethertype=0x0806)


def pcap(frames, big_endian=False, start=1_700_000_000):
    e = ">" if big_endian else "<"
    out = struct.pack(e + "IHHiIII", 0xA1B2C3D4, 2, 4, 0, 0, 65535, 1)
    for i, frame in enumerate(frames):
        out += struct.pack(e + "IIII", start + i, 250_000, len(frame), len(frame)) + frame
    return out
