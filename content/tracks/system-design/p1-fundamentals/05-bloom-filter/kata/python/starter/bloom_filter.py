from typing import Self


class BloomFilter:
    """A Bloom filter: no false negatives, a tunable rate of false positives."""

    def __init__(self, bits: int, hashes: int) -> None:
        raise NotImplementedError("todo filter")

    @classmethod
    def for_capacity(cls, expected_items: int, false_positive_rate: float) -> Self:
        """A filter sized for this many items at this false-positive rate."""
        raise NotImplementedError("todo size for a capacity")

    def add(self, item: str) -> None:
        raise NotImplementedError("todo add")

    def might_contain(self, item: str) -> bool:
        """False: never added. True: probably added."""
        raise NotImplementedError("todo might contain")

    def bit_count(self) -> int:
        raise NotImplementedError("todo bit count")

    def hash_count(self) -> int:
        raise NotImplementedError("todo hash count")

    def bits_set(self) -> int:
        raise NotImplementedError("todo bits set")

    def items_added(self) -> int:
        raise NotImplementedError("todo items added")

    def expected_false_positive_rate(self) -> float:
        """(1 - e^(-k n / m))^k for the items added so far."""
        raise NotImplementedError("todo expected rate")
