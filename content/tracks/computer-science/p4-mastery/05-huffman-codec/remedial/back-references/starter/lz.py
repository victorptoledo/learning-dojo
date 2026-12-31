"""LZ77: repeated text becomes a pointer to its first copy."""

type Token = int | tuple[int, int]

SHORTEST = 3
LONGEST = 255


def compress(data: bytes, window: int = 4096) -> list[Token]:
    raise NotImplementedError("todo compress")


def decompress(tokens: list[Token]) -> bytes:
    raise NotImplementedError("todo decompress")


def size(tokens: list[Token]) -> int:
    raise NotImplementedError("todo size")
