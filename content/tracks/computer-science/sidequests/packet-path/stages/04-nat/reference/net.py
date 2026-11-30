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


# --- stage 4: NAT ----------------------------------------------------------------------------


class Nat:
    def __init__(self, public_ip, clock, ports=range(40000, 40100), timeout=60.0):
        self.public_ip = public_ip
        self.clock = clock
        self.ports = ports
        self.timeout = timeout
        self.by_private = {}  # (proto, ip, port) -> public port
        self.by_public = {}  # (proto, public port) -> mapping

    def _expire(self):
        now = self.clock()
        for key, mapping in list(self.by_public.items()):
            if now - mapping["used"] >= self.timeout:
                del self.by_public[key]
                del self.by_private[(key[0], *mapping["private"])]

    def outbound(self, proto, src, sport, dst, dport):
        self._expire()
        key = (proto, src, sport)
        if key in self.by_private:
            mapping = self.by_public[(proto, self.by_private[key])]
        else:
            free = next((p for p in self.ports if (proto, p) not in self.by_public), None)
            if free is None:
                raise ValueError("no free port")
            mapping = {"private": (src, sport), "port": free, "peers": set(), "used": 0.0}
            self.by_private[key] = free
            self.by_public[(proto, free)] = mapping
        mapping["peers"].add((dst, dport))
        mapping["used"] = self.clock()
        return self.public_ip, mapping["port"]

    def inbound(self, proto, src, sport, public_port):
        self._expire()
        mapping = self.by_public.get((proto, public_port))
        if mapping is None or (src, sport) not in mapping["peers"]:
            return None
        mapping["used"] = self.clock()
        return mapping["private"]

    def active(self):
        self._expire()
        return len(self.by_public)
