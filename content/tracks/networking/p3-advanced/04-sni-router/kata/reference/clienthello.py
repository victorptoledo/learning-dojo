"""Read the server name from a TLS ClientHello and route on it. See README.md."""

from dataclasses import dataclass


class Incomplete(Exception):
    """More bytes are needed."""


@dataclass(frozen=True)
class Hello:
    sni: str | None
    alpn: tuple[str, ...]
    versions: tuple[int, ...]


MAX_RECORD = 16384
MAX_HANDSHAKE = 65536


class _Reader:
    """Takes bytes from the front; running out raises the error it was given."""

    def __init__(self, data: bytes, error: type[Exception]):
        self._data, self._at, self._error = data, 0, error

    def __bool__(self) -> bool:
        return self._at < len(self._data)

    def take(self, size: int) -> bytes:
        data = self._data[self._at:self._at + size]
        if len(data) < size:
            raise self._error("the data ends too early")
        self._at += size
        return data

    def number(self, size: int) -> int:
        return int.from_bytes(self.take(size))

    def block(self, length_size: int) -> "_Reader":
        """A block with its length in front, as a reader of its own."""
        return _Reader(self.take(self.number(length_size)), ValueError)

    def rest(self) -> bytes:
        return self.take(len(self._data) - self._at)


def _handshake(data: bytes) -> bytes:
    """The ClientHello, joined from as many records as it takes."""
    records = _Reader(data, Incomplete)
    joined = b""
    while True:
        if records.number(1) != 22:
            raise ValueError("not a TLS handshake record")
        if records.number(1) != 3:
            raise ValueError("not a TLS version")
        records.take(1)
        length = records.number(2)
        if not 1 <= length <= MAX_RECORD:
            raise ValueError("bad record length")
        # The type and the length are checked even when the record has not fully arrived.
        try:
            joined += records.take(length)
            whole = True
        except Incomplete:
            joined += records.rest()
            whole = False
        if joined and joined[0] != 1:
            raise ValueError("not a ClientHello")
        if len(joined) >= 4:
            size = int.from_bytes(joined[1:4])
            if size > MAX_HANDSHAKE:
                raise ValueError("handshake message too long")
            if len(joined) >= 4 + size:
                return joined[4:4 + size]
        if not whole:
            raise Incomplete("the record has not fully arrived")


def parse(data: bytes) -> Hello:
    hello = _Reader(_handshake(data), ValueError)
    versions: tuple[int, ...] = (hello.number(2),)
    sni, alpn = None, ()
    hello.take(32)
    hello.block(1)
    hello.block(2)
    hello.block(1)
    extensions = hello.block(2) if hello else _Reader(b"", ValueError)
    while extensions:
        kind, body = extensions.number(2), extensions.block(2)
        if kind == 0:
            names = body.block(2)
            while names:
                name_type, name = names.number(1), names.block(2).rest()
                if name_type == 0 and sni is None:
                    sni = name.decode("ascii", "replace").lower()
        elif kind == 16:
            protocols, found = body.block(2), []
            while protocols:
                found.append(protocols.block(1).rest().decode("ascii", "replace"))
            alpn = tuple(found)
        elif kind == 43:
            listed, numbers = body.block(1), []
            while listed:
                numbers.append(listed.number(2))
            versions = tuple(numbers)
    return Hello(sni, alpn, versions)


def choose(hello: Hello, routes: dict[str, str], default: str | None = None) -> str | None:
    if hello.sni is None:
        return default
    known = {name.lower(): backend for name, backend in routes.items()}
    if hello.sni in known:
        return known[hello.sni]
    _, dot, parent = hello.sni.partition(".")
    return known.get(f"*.{parent}", default) if dot else default
