"""Who sent a request that may have come through reverse proxies."""

from collections.abc import Iterable, Sequence
from ipaddress import IPv4Network

from models import ClientInfo


def resolve(
    remote_addr: str, headers: Iterable[tuple[str, str]], trusted: Sequence[IPv4Network]
) -> ClientInfo:
    """The client, believing the X-Forwarded headers only when they come from a trusted proxy."""
    raise NotImplementedError("todo find the client")
