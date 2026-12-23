"""Read the server name from a TLS ClientHello and route on it. See README.md."""

from dataclasses import dataclass


class Incomplete(Exception):
    """More bytes are needed."""


@dataclass(frozen=True)
class Hello:
    sni: str | None
    alpn: tuple[str, ...]
    versions: tuple[int, ...]


def parse(data: bytes) -> Hello:
    raise NotImplementedError("todo: join the records, then read the ClientHello and its extensions")


def choose(hello: Hello, routes: dict[str, str], default: str | None = None) -> str | None:
    raise NotImplementedError("todo: exact name, then wildcard, then default")
