"""A DHCP server: who gets which address, the messages on the wire, and the conversation."""

import struct
from dataclasses import dataclass
from ipaddress import IPv4Address, IPv4Network

OFFER_HOLD = 60  # seconds that an offered address is kept for the client


@dataclass(frozen=True)
class Lease:
    mac: str
    ip: IPv4Address
    expires: int


class Pool:
    """The addresses of one network. MAC addresses are lower case, with colons."""

    def __init__(self, network, first, last, lease=3600, reservations=None):
        """Texts, except `lease` (seconds) and `reservations`, a dict of MAC address to address."""
        self.network = IPv4Network(network)
        self.first, self.last, self.lease = IPv4Address(first), IPv4Address(last), lease
        self.reservations = {mac: IPv4Address(ip) for mac, ip in (reservations or {}).items()}
        usable = range(int(self.network.network_address) + 1, int(self.network.broadcast_address))
        ends = [self.first, self.last, *self.reservations.values()]
        if self.first > self.last or any(int(ip) not in usable for ip in ends):
            raise ValueError("the range and the reservations must be usable addresses of the network")
        if len(set(self.reservations.values())) < len(self.reservations):
            raise ValueError("two reservations for one address")
        self._leases = {}  # ip -> Lease, also expired ones: they remember who had the address
        self._offers = {}  # ip -> Lease
        self._declined = {}  # ip -> until when

    def _in_range(self, ip):
        return self.first <= ip <= self.last and ip not in self.reservations.values()

    def _free(self, ip, mac, now):
        """Nobody else holds the address now."""
        if self._declined.get(ip, now) > now:
            return False
        held = (self._leases.get(ip), self._offers.get(ip))
        return not any(x and x.mac != mac and x.expires > now for x in held)

    def offer(self, mac, now, wanted=None):
        """The address to offer (kept for OFFER_HOLD seconds), or None if there is none."""
        ip = self._choose(mac, now, wanted)
        if ip is not None:
            self._offers = {k: v for k, v in self._offers.items() if v.mac != mac}
            self._offers[ip] = Lease(mac, ip, now + OFFER_HOLD)
        return ip

    def _choose(self, mac, now, wanted):
        if mac in self.reservations:
            ip = self.reservations[mac]
            return ip if self._free(ip, mac, now) else None
        for known in (self._offers, self._leases):
            for lease in known.values():
                if lease.mac == mac and self._in_range(lease.ip) and self._free(lease.ip, mac, now):
                    return lease.ip
        if wanted is not None and self._in_range(wanted) and self._free(wanted, mac, now):
            return wanted
        addresses = map(IPv4Address, range(int(self.first), int(self.last) + 1))
        free = [ip for ip in addresses if self._in_range(ip) and self._free(ip, mac, now)]
        return min(free, key=lambda ip: (self._last_used(ip), ip), default=None)

    def _last_used(self, ip):
        return self._leases[ip].expires if ip in self._leases else -1

    def commit(self, mac, ip, now):
        """Give or renew the lease. None if the client may not have that address."""
        reserved = self.reservations.get(mac)
        allowed = ip == reserved if reserved else self._in_range(ip)
        if not allowed or not self._free(ip, mac, now):
            return None
        self._offers = {k: v for k, v in self._offers.items() if v.mac != mac}
        self._leases = {k: v for k, v in self._leases.items() if v.mac != mac}
        self._leases[ip] = Lease(mac, ip, now + self.lease)
        return self._leases[ip]

    def release(self, mac, ip, now):
        """The client gives the address back. Ignored if it is not the owner."""
        lease = self._leases.get(ip)
        if lease and lease.mac == mac and lease.expires > now:
            self._leases[ip] = Lease(mac, ip, now)

    def decline(self, mac, ip, now):
        """The client found somebody else using the address. Do not give it for one lease time."""
        held = (self._leases.get(ip), self._offers.get(ip))
        if any(x and x.mac == mac and x.expires > now for x in held):
            self._leases.pop(ip, None)
            self._offers.pop(ip, None)
            self._declined[ip] = now + self.lease

    def active(self, now):
        """The leases that have not expired, by address."""
        return sorted((x for x in self._leases.values() if x.expires > now), key=lambda x: x.ip)


COOKIE = bytes([99, 130, 83, 99])
HEADER = struct.Struct("!BBBBIHH4s4s4s4s16s64s128s")
ANY = IPv4Address("0.0.0.0")
MASK, ROUTER, DNS, HOSTNAME, REQUESTED, LEASE_TIME, TYPE, SERVER_ID, PARAMETERS, TEXT, T1, T2 = (
    1, 3, 6, 12, 50, 51, 53, 54, 55, 56, 58, 59,
)  # fmt: skip


@dataclass
class Message:
    op: int  # 1 from a client, 2 from a server
    xid: int
    mac: str
    options: dict[int, bytes]
    ciaddr: IPv4Address = ANY  # the address that the client already uses
    yiaddr: IPv4Address = ANY  # "your" address: what the server gives
    siaddr: IPv4Address = ANY
    giaddr: IPv4Address = ANY  # the relay agent
    broadcast: bool = False
    hops: int = 0
    secs: int = 0


def encode(message):
    """The bytes of a message, at least 300 of them."""
    addresses = (message.ciaddr, message.yiaddr, message.siaddr, message.giaddr)
    out = HEADER.pack(
        message.op, 1, 6, message.hops, message.xid, message.secs, 0x8000 if message.broadcast else 0,
        *(ip.packed for ip in addresses), bytes.fromhex(message.mac.replace(":", "")), b"", b"",
    )  # fmt: skip
    out += COOKIE
    for code, value in message.options.items():
        if not 0 < code < 255:
            raise ValueError(f"bad option {code}")
        for start in range(0, len(value) or 1, 255):
            part = value[start : start + 255]
            out += bytes([code, len(part)]) + part
    return (out + b"\xff").ljust(300, b"\0")


def decode(data):
    """The message in some bytes. ValueError if it is not a DHCP message over Ethernet."""
    if len(data) < HEADER.size + 4 or data[HEADER.size : HEADER.size + 4] != COOKIE:
        raise ValueError("not a DHCP message")
    op, htype, hlen, hops, xid, secs, flags, *addresses, chaddr, _, _ = HEADER.unpack_from(data)
    if op not in (1, 2) or htype != 1 or hlen != 6:
        raise ValueError("not a DHCP message over Ethernet")
    options = _options(data[HEADER.size + 4 :])
    return Message(
        op, xid, chaddr[:6].hex(":"), options, *map(IPv4Address, addresses),
        broadcast=bool(flags & 0x8000), hops=hops, secs=secs,
    )  # fmt: skip


def _options(data):
    options, pos = {}, 0
    while pos < len(data):
        code = data[pos]
        if code == 255:
            return options
        pos += 1
        if code == 0:
            continue
        if pos >= len(data) or pos + 1 + data[pos] > len(data):
            raise ValueError("option cut short")
        end = pos + 1 + data[pos]
        options[code] = options.get(code, b"") + data[pos + 1 : end]
        pos = end
    raise ValueError("no end option")
