from collections.abc import Sequence
from dataclasses import dataclass

SYMBOLS = 256


@dataclass(frozen=True)
class Archive:
    """The code length of each byte value, the number of bits written and the packed bits."""

    lengths: tuple[int, ...]
    bit_count: int
    bits: bytes


def code_lengths(frequencies: Sequence[int]) -> tuple[int, ...]:
    """The Huffman code length of each byte value, 0 for the unused ones."""
    raise NotImplementedError("todo code lengths")


def canonical_codes(lengths: Sequence[int]) -> tuple[int, ...]:
    """The canonical code of each byte value, 0 for the unused ones."""
    raise NotImplementedError("todo canonical codes")


def encode(data: bytes) -> Archive:
    """Compresses bytes into an archive."""
    raise NotImplementedError("todo encode")


def decode(archive: Archive) -> bytes:
    """Restores the bytes of an archive; a damaged archive raises ValueError."""
    raise NotImplementedError("todo decode")
