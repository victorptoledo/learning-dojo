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


DISCOVER, OFFER, REQUEST, DECLINE, ACK, NAK, RELEASE, INFORM = range(1, 9)


@dataclass
class Scope:
    """A pool and what its clients must know."""

    pool: Pool
    router: IPv4Address
    dns: list[IPv4Address]


class Server:
    def __init__(self, address, scopes, clock):
        self.address, self.scopes, self.clock = IPv4Address(address), scopes, clock

    def handle(self, request):
        """The reply to a message, or None when the server must keep silent."""
        kind = request.options.get(TYPE, b"")
        near = request.giaddr if request.giaddr != ANY else self.address
        scope = self._scope(near)
        if request.op != 1 or len(kind) != 1 or scope is None:
            return None
        if any(len(request.options.get(code, bytes(4))) != 4 for code in (REQUESTED, SERVER_ID)):
            return None
        actions = {
            DISCOVER: self._discover, REQUEST: self._request, DECLINE: self._decline,
            RELEASE: self._release, INFORM: self._inform,
        }  # fmt: skip
        action = actions.get(kind[0])
        return action(request, scope, self.clock()) if action else None

    def _scope(self, address):
        return next((s for s in self.scopes if address in s.pool.network), None)

    def _discover(self, request, scope, now):
        ip = scope.pool.offer(request.mac, now, _address(request, REQUESTED))
        return self._reply(request, scope, OFFER, ip) if ip else None

    def _request(self, request, scope, now):
        chosen, wanted = _address(request, SERVER_ID), _address(request, REQUESTED)
        if chosen and chosen != self.address:
            return None  # the client accepted the offer of another server
        ip = wanted or request.ciaddr
        if ip == ANY:
            return None
        if ip not in scope.pool.network:
            return self._nak(request, "wrong network")
        known = any(x.mac == request.mac for x in scope.pool.active(now))
        if not chosen and wanted and not known and request.mac not in scope.pool.reservations:
            return None  # INIT-REBOOT of a client that this server does not know
        if scope.pool.commit(request.mac, ip, now) is None:
            return self._nak(request, "address not available")
        return self._reply(request, scope, ACK, ip)

    def _decline(self, request, scope, now):
        ip = _address(request, REQUESTED)
        if ip and _address(request, SERVER_ID) == self.address:
            scope.pool.decline(request.mac, ip, now)

    def _release(self, request, scope, now):
        owner = self._scope(request.ciaddr)
        if owner and _address(request, SERVER_ID) == self.address:
            owner.pool.release(request.mac, request.ciaddr, now)

    def _inform(self, request, scope, now):
        return self._reply(request, scope, ACK, None)

    def _reply(self, request, scope, kind, ip):
        lease = scope.pool.lease
        options = {TYPE: bytes([kind]), SERVER_ID: self.address.packed}
        if ip:
            times = ((LEASE_TIME, lease), (T1, lease // 2), (T2, lease * 7 // 8))
            options |= {code: seconds.to_bytes(4) for code, seconds in times}
        offered = {
            MASK: scope.pool.network.netmask.packed,
            ROUTER: scope.router.packed,
            DNS: b"".join(ip.packed for ip in scope.dns),
        }
        asked = request.options.get(PARAMETERS)
        options |= {c: v for c, v in offered.items() if v and (asked is None or c in asked)}
        ciaddr = request.ciaddr if kind == ACK else ANY
        return Message(
            2, request.xid, request.mac, options, ciaddr, ip or ANY,
            giaddr=request.giaddr, broadcast=request.broadcast,
        )  # fmt: skip

    def _nak(self, request, text):
        options = {TYPE: bytes([NAK]), SERVER_ID: self.address.packed, TEXT: text.encode()}
        relayed = request.giaddr != ANY
        return Message(
            2, request.xid, request.mac, options,
            giaddr=request.giaddr, broadcast=relayed or request.broadcast,
        )  # fmt: skip


def destination(reply):
    """Where to send a reply: (address, port)."""
    if reply.giaddr != ANY:
        return reply.giaddr, 67
    if reply.options[TYPE] != bytes([NAK]) and reply.ciaddr != ANY:
        return reply.ciaddr, 68
    return IPv4Address("255.255.255.255"), 68


def _address(message, code):
    return IPv4Address(message.options[code]) if code in message.options else None
