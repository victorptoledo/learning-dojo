"""ClientHellos for the tests: built by hand, or taken from Python's ssl module, offline."""

import ssl


def extension(kind: int, data: bytes) -> bytes:
    return kind.to_bytes(2) + len(data).to_bytes(2) + data


def message(extensions: bytes) -> bytes:
    """A handshake message. `extensions` already has its 2-byte length, or is empty."""
    body = b"\x03\x03" + bytes(32) + b"\x00" + b"\x00\x02\x13\x01" + b"\x01\x00" + extensions
    return b"\x01" + len(body).to_bytes(3) + body


def records(handshake: bytes, size: int = 16384) -> bytes:
    """The handshake data cut into records of at most `size` bytes."""
    pieces = [handshake[i:i + size] for i in range(0, len(handshake), size)]
    return b"".join(b"\x16\x03\x01" + len(piece).to_bytes(2) + piece for piece in pieces)


def hello(sni=None, alpn=(), versions=(), before=b"", record_size=16384) -> bytes:
    block = before
    if sni is not None:
        entry = b"\x00" + len(sni).to_bytes(2) + sni.encode()
        block += extension(0, len(entry).to_bytes(2) + entry)
    if alpn:
        names = b"".join(bytes([len(name)]) + name.encode() for name in alpn)
        block += extension(16, len(names).to_bytes(2) + names)
    if versions:
        numbers = b"".join(version.to_bytes(2) for version in versions)
        block += extension(43, bytes([len(numbers)]) + numbers)
    return records(message(len(block).to_bytes(2) + block), record_size)


def real(sni: str | None, alpn=()) -> bytes:
    """What OpenSSL sends first, without any network: the bytes go to a memory buffer."""
    context = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
    context.check_hostname = False
    context.verify_mode = ssl.CERT_NONE
    if alpn:
        context.set_alpn_protocols(list(alpn))
    outgoing = ssl.MemoryBIO()
    connection = context.wrap_bio(ssl.MemoryBIO(), outgoing, server_hostname=sni)
    try:
        connection.do_handshake()
    except ssl.SSLWantReadError:
        pass
    return outgoing.read()
