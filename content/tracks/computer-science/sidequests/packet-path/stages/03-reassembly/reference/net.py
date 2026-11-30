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


# --- stage 2: routing ------------------------------------------------------------------------


@dataclass(frozen=True)
class Route:
    network: str
    next_hop: str | None
    interface: str


@dataclass(frozen=True)
class Forwarded:
    interface: str
    next_hop: str
    packet: bytes


@dataclass(frozen=True)
class Dropped:
    reason: str


class RoutingTable:
    def __init__(self):
        self.routes = {}

    def add(self, cidr, next_hop, interface):
        network = ipaddress.IPv4Network(cidr)  # strict: host bits set is a ValueError
        if next_hop is not None:
            ipaddress.IPv4Address(next_hop)
        self.routes[network] = Route(str(network), next_hop, interface)

    def lookup(self, address):
        target = ipaddress.IPv4Address(address)
        matches = [network for network in self.routes if target in network]
        if not matches:
            return None
        return self.routes[max(matches, key=lambda network: network.prefixlen)]


def forward(table, packet):
    try:
        parsed = parse_ipv4(packet)
    except ValueError as error:
        return Dropped(f"malformed: {error}")
    if parsed.ttl <= 1:
        return Dropped("ttl exceeded")
    route = table.lookup(parsed.dst)
    if route is None:
        return Dropped("no route")
    header_length = (packet[0] & 0x0F) * 4
    header = bytearray(packet[:header_length])
    header[8] -= 1
    header[10:12] = b"\0\0"
    header[10:12] = struct.pack("!H", checksum(bytes(header)))
    return Forwarded(route.interface, route.next_hop or parsed.dst, bytes(header) + packet[header_length:])


# --- stage 3: TCP reassembly -----------------------------------------------------------------

MOD = 2**32
WINDOW = 65535


class Reassembler:
    def __init__(self, initial_seq):
        self.ack = initial_seq % MOD
        self.held = {}  # offset from ack -> byte

    @property
    def buffered(self):
        return len(self.held)

    def receive(self, seq, data):
        offset = (seq - self.ack) % MOD
        if offset >= MOD // 2:  # starts before ack: drop what was already delivered
            already = MOD - offset
            if already >= len(data):
                return b""
            data, offset = data[already:], 0
        for i, byte in enumerate(data[: max(0, WINDOW - offset)]):
            self.held.setdefault(offset + i, byte)
        ready = bytearray()
        while len(ready) in self.held:
            ready.append(self.held[len(ready)])
        if ready:
            self.held = {position - len(ready): byte for position, byte in self.held.items() if position >= len(ready)}
            self.ack = (self.ack + len(ready)) % MOD
        return bytes(ready)
