import math
from collections.abc import Iterator
from typing import Self

from hashing import hash128


class BloomFilter:
    """A Bloom filter (the Bloom Filter kata, solved)."""

    def __init__(self, bits: int, hashes: int) -> None:
        self._size = bits
        self._hashes = hashes
        self._bits = bytearray((bits + 7) // 8)

    @classmethod
    def for_capacity(cls, expected_items: int, false_positive_rate: float) -> Self:
        bits = math.ceil(-expected_items * math.log(false_positive_rate) / math.log(2) ** 2)
        return cls(bits, max(1, round(bits / expected_items * math.log(2))))

    def add(self, item: str) -> None:
        for position in self._positions(item):
            self._bits[position >> 3] |= 1 << (position & 7)

    def might_contain(self, item: str) -> bool:
        return all(self._bits[p >> 3] & 1 << (p & 7) for p in self._positions(item))

    def _positions(self, item: str) -> Iterator[int]:
        h1, h2 = hash128(item)
        return ((h1 + i * h2) % self._size for i in range(self._hashes))
