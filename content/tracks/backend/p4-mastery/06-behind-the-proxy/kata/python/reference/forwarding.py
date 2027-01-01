"""Who sent a request that may have come through reverse proxies."""

from collections.abc import Iterable, Sequence
from ipaddress import IPv4Network

from models import ClientInfo
from networks import is_trusted


def split_values(text: str) -> list[str]:
    """The comma-separated values, trimmed, without the empty ones."""
    return [value.strip() for value in text.split(",") if value.strip()]


def resolve(
    remote_addr: str, headers: Iterable[tuple[str, str]], trusted: Sequence[IPv4Network]
) -> ClientInfo:
    """The client, believing the X-Forwarded headers only when they come from a trusted proxy."""
    values: dict[str, list[str]] = {}
    for name, line in headers:
        values.setdefault(name.lower(), []).extend(split_values(line))

    def last(name: str) -> str | None:
        return values[name][-1] if values.get(name) else None

    if not is_trusted(remote_addr, trusted):
        return ClientInfo(remote_addr, "http", last("host"))
    chain = [*values.get("x-forwarded-for", []), remote_addr]
    client = next((ip for ip in reversed(chain) if not is_trusted(ip, trusted)), chain[0])
    scheme = (last("x-forwarded-proto") or "http").lower()
    if scheme not in ("http", "https"):
        scheme = "http"
    return ClientInfo(client, scheme, last("x-forwarded-host") or last("host"))
    # ... then walk X-Forwarded-For plus remote_addr from the right
