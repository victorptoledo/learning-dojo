import heapq
import math


def to_bits(vector: list[float]) -> int:
    return sum(1 << i for i, number in enumerate(vector) if number > 0)


def distance(a: int, b: int) -> int:
    return (a ^ b).bit_count()


def cosine(a: list[float], b: list[float]) -> float:
    lengths = math.hypot(*a) * math.hypot(*b)
    return math.sumprod(a, b) / lengths if lengths else 0.0


class BitIndex:
    def __init__(self, dimensions: int) -> None:
        self.dimensions = dimensions
        self.vector_reads = 0
        self._bits: dict[str, int] = {}
        self._vectors: dict[str, list[float]] = {}

    def _check(self, vector: list[float]) -> None:
        if len(vector) != self.dimensions:
            raise ValueError(f"expected {self.dimensions} dimensions, got {len(vector)}")

    def add(self, key: str, vector: list[float]) -> None:
        self._check(vector)
        self._bits[key] = to_bits(vector)
        self._vectors[key] = list(vector)

    def search(self, query: list[float], k: int, more: int = 4) -> list[tuple[str, float]]:
        self._check(query)
        bits = to_bits(query)
        candidates = heapq.nsmallest(k * more, self._bits, key=lambda key: (distance(bits, self._bits[key]), key))
        self.vector_reads += len(candidates)
        scored = [(key, cosine(query, self._vectors[key])) for key in candidates]
        return sorted(scored, key=lambda pair: (-pair[1], pair[0]))[:k]


def recall(found: list[str], truth: list[str]) -> float:
    return len(set(found) & set(truth)) / len(set(truth)) if truth else 1.0
