"""LZ77: repeated text becomes a pointer to its first copy."""

type Token = int | tuple[int, int]

SHORTEST = 3
LONGEST = 255


def _match_length(data: bytes, start: int, here: int) -> int:
    most = min(LONGEST, len(data) - here)
    length = 0
    while length < most and data[start + length] == data[here + length]:
        length += 1
    return length


def _best_match(data: bytes, here: int, window: int) -> tuple[int, int]:
    """The distance and the length of the longest match. The nearest one wins."""
    best = (0, 0)
    for distance in range(1, min(window, here) + 1):
        length = _match_length(data, here - distance, here)
        if length > best[1]:
            best = (distance, length)
    return best


def compress(data: bytes, window: int = 4096) -> list[Token]:
    tokens: list[Token] = []
    here = 0
    while here < len(data):
        distance, length = _best_match(data, here, window)
        if length >= SHORTEST:
            tokens.append((distance, length))
            here += length
        else:
            tokens.append(data[here])
            here += 1
    return tokens


def decompress(tokens: list[Token]) -> bytes:
    output = bytearray()
    for token in tokens:
        if isinstance(token, int):
            output.append(token)
            continue
        distance, length = token
        if not 1 <= distance <= len(output) or length < 1:
            raise ValueError(f"cannot copy {length} bytes from {distance} back")
        # One byte at a time: the copy may read what it has just written.
        for _ in range(length):
            output.append(output[-distance])
    return bytes(output)


def size(tokens: list[Token]) -> int:
    content = sum(1 if isinstance(token, int) else 3 for token in tokens)
    return content + (len(tokens) + 7) // 8
