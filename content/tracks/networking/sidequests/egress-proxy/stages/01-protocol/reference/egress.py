"""An egress proxy: SOCKS5, a relay that keeps up, a policy, and a service that can be operated."""

from dataclasses import dataclass
from ipaddress import IPv4Address, IPv6Address, ip_address

NO_AUTH, PASSWORD, NO_METHOD = 0, 2, 0xFF
IPV4, DOMAIN, IPV6 = 1, 3, 4
OK, FAILURE, DENIED, NO_NETWORK, NO_HOST, REFUSED, _TTL, BAD_COMMAND, BAD_ADDRESS = range(9)


@dataclass(frozen=True)
class Request:
    command: int  # 1 is CONNECT
    host: str  # an address, or a name in lower case without a final dot
    port: int


class SocksError(Exception):
    """The request must be answered with this code."""

    def __init__(self, code):
        super().__init__(f"SOCKS error {code}")
        self.code = code


def parse_greeting(data):
    """(methods, bytes used), or None if more bytes are needed."""
    if data and data[0] != 5:
        raise ValueError("not SOCKS5")
    if len(data) < 2 or len(data) < 2 + data[1]:
        return None
    return list(data[2 : 2 + data[1]]), 2 + data[1]


def choose_method(methods, password):
    """The method to use when the proxy asks for a password, or not."""
    wanted = PASSWORD if password else NO_AUTH
    return wanted if wanted in methods else NO_METHOD


def parse_password(data):
    """((user, password), bytes used), or None if more bytes are needed."""
    if data and data[0] != 1:
        raise ValueError("not a password message")
    texts, pos = [], 1
    for _ in range(2):
        if len(data) <= pos or len(data) < pos + 1 + data[pos]:
            return None
        texts.append(bytes(data[pos + 1 : pos + 1 + data[pos]]).decode())
        pos += 1 + data[pos]
    return tuple(texts), pos


def parse_request(data):
    """(Request, bytes used), or None if more bytes are needed."""
    if data and data[0] != 5:
        raise ValueError("not SOCKS5")
    if len(data) < 5:
        return None
    kind = data[3]
    if kind not in (IPV4, DOMAIN, IPV6):
        raise SocksError(BAD_ADDRESS)
    start, size = (5, data[4]) if kind == DOMAIN else (4, 4 if kind == IPV4 else 16)
    end = start + size
    if len(data) < end + 2:
        return None
    raw = bytes(data[start:end])
    if kind == DOMAIN:
        host = raw.decode("ascii").lower().removesuffix(".")
        if not host or not host.isprintable() or " " in host:
            raise ValueError("bad name")
    else:
        host = str(IPv4Address(raw) if kind == IPV4 else IPv6Address(raw))
    return Request(data[1], host, int.from_bytes(data[end : end + 2])), end + 2


def encode_reply(code, host="0.0.0.0", port=0):
    """The answer to a request. `host` is always an address."""
    address = ip_address(host)
    kind = IPV4 if address.version == 4 else IPV6
    return bytes([5, code, 0, kind]) + address.packed + port.to_bytes(2)
