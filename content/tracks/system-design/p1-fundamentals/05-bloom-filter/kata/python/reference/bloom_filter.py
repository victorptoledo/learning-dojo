import math
from collections.abc import Iterator
from typing import Self

from hashing import hash128


class BloomFilter:
    """A Bloom filter: no false negatives, a tunable rate of false positives."""

    def __init__(self, bits: int, hashes: int) -> None:
        if bits < 1 or hashes < 1:
            raise ValueError("a filter needs at least one bit and one hash")
        self._size = bits
        self._hashes = hashes
        self._bits = bytearray((bits + 7) // 8)
        self._added = 0

    @classmethod
    def for_capacity(cls, expected_items: int, false_positive_rate: float) -> Self:
        """A filter sized for this many items at this false-positive rate."""
        if expected_items < 1:
            raise ValueError("expect at least one item")
        if not 0 < false_positive_rate < 1:
            raise ValueError("the false-positive rate must be between 0 and 1")
        bits = math.ceil(-expected_items * math.log(false_positive_rate) / math.log(2) ** 2)
        if bits >= 2**31:
            raise ValueError(f"too many bits for one filter: {bits}")
        return cls(bits, max(1, round(bits / expected_items * math.log(2))))

    def add(self, item: str) -> None:
        for position in self._positions(item):
            self._bits[position >> 3] |= 1 << (position & 7)
        self._added += 1

    def might_contain(self, item: str) -> bool:
        """False: never added. True: probably added."""
        return all(self._bits[p >> 3] & 1 << (p & 7) for p in self._positions(item))

    def bit_count(self) -> int:
        return self._size

    def hash_count(self) -> int:
        return self._hashes

    def bits_set(self) -> int:
        return int.from_bytes(self._bits).bit_count()

    def items_added(self) -> int:
        return self._added

    def expected_false_positive_rate(self) -> float:
        """(1 - e^(-k n / m))^k for the items added so far."""
        return (1 - math.exp(-self._hashes * self._added / self._size)) ** self._hashes

    def _positions(self, item: str) -> Iterator[int]:
        h1, h2 = hash128(item)
        return ((h1 + i * h2) % self._size for i in range(self._hashes))
