from dataclasses import dataclass

SHORTEST = 20


@dataclass(frozen=True)
class Header:
    length: int
    total: int
    ttl: int
    protocol: int
    source: str
    target: str


def checksum(data: bytes) -> int:
    if len(data) % 2:
        data += b"\0"
    total = sum(int.from_bytes(data[i : i + 2], "big") for i in range(0, len(data), 2))
    while total > 0xFFFF:
        total = (total >> 16) + (total & 0xFFFF)
    return total ^ 0xFFFF


def read(packet: bytes) -> Header:
    if len(packet) < SHORTEST:
        raise ValueError("too short for a header")
    version, length = packet[0] >> 4, (packet[0] & 0x0F) * 4
    total = int.from_bytes(packet[2:4], "big")
    if version != 4:
        raise ValueError(f"version {version}")
    if not SHORTEST <= length <= len(packet):
        raise ValueError(f"a header of {length} bytes")
    if not length <= total <= len(packet):
        raise ValueError(f"a packet of {total} bytes")
    if checksum(packet[:length]) != 0:
        raise ValueError("wrong checksum")
    source, target = (".".join(map(str, packet[start : start + 4])) for start in (12, 16))
    return Header(length, total, packet[8], packet[9], source, target)


def forward(packet: bytes) -> bytes | None:
    header = read(packet)
    if header.ttl <= 1:
        return None
    changed = bytearray(packet)
    changed[8] -= 1
    changed[10:12] = b"\0\0"
    changed[10:12] = checksum(changed[: header.length]).to_bytes(2, "big")
    return bytes(changed)
