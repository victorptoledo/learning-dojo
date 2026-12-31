"""Numbers and their bytes, in both orders."""

MAGIC = b"SENS"
MARKS = {b"\x01\x02": "big", b"\x02\x01": "little"}
PER_LINE = 8


def _big_first(data: bytes, order: str) -> bytes:
    if order == "big":
        return data
    if order == "little":
        return data[::-1]
    raise ValueError(f"unknown byte order: {order}")


def read_uint(data: bytes, order: str) -> int:
    number = 0
    for byte in _big_first(data, order):
        number = number << 8 | byte
    return number


def write_uint(number: int, size: int, order: str) -> bytes:
    if number < 0 or number >> (8 * size):
        raise OverflowError(f"{number} does not fit in {size} bytes")
    data = bytes(number >> (8 * place) & 0xFF for place in reversed(range(size)))
    return _big_first(data, order)


def swap(number: int, size: int) -> int:
    return read_uint(write_uint(number, size, "big"), "little")


def dump(data: bytes) -> str:
    lines = []
    for start in range(0, len(data), PER_LINE):
        row = data[start : start + PER_LINE]
        numbers = " ".join(f"{byte:02x}" for byte in row)
        text = "".join(chr(byte) if 0x20 <= byte <= 0x7E else "." for byte in row)
        lines.append(f"{start:04x}  {numbers:<{PER_LINE * 3 - 1}}  {text}")
    return "\n".join(lines)


def parse(data: bytes) -> dict:
    if data[:4] != MAGIC:
        raise ValueError("this is not a file of the sensor")
    order = MARKS.get(data[4:6])
    if order is None:
        raise ValueError("the mark is wrong")
    count, body = read_uint(data[6:8], order), data[8:]
    if len(data) < 8 or len(body) != 2 * count:
        raise ValueError("the file has the wrong length")
    values = [read_uint(body[i : i + 2], order) for i in range(0, len(body), 2)]
    return {"values": values, "order": order}
