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
    raise NotImplementedError("todo: read the version, the number of methods and the methods")


def choose_method(methods, password):
    """The method to use when the proxy asks for a password, or not."""
    raise NotImplementedError("todo: only one method is acceptable in each case")


def parse_password(data):
    """((user, password), bytes used), or None if more bytes are needed."""
    raise NotImplementedError("todo: RFC 1929: version 1, then two texts with their lengths")


def parse_request(data):
    """(Request, bytes used), or None if more bytes are needed."""
    raise NotImplementedError("todo: the address has three possible forms")


def encode_reply(code, host="0.0.0.0", port=0):
    """The answer to a request. `host` is always an address."""
    raise NotImplementedError("todo: version, code, reserved, and the address with its type")
