"""Range queries: a difference array, a Fenwick tree, a sparse table and a segment tree."""

from collections.abc import Iterable


def apply_range_adds(n: int, updates: Iterable[tuple[int, int, int]]) -> list[int]:
    """n zeros after adding each update (lo, hi, delta) to the positions of [lo, hi)."""
    raise NotImplementedError("todo apply range adds")


class Fenwick:
    """Changes of one value and sums of a range in O(log n), and a search by prefix."""

    def __init__(self, values: Iterable[int]) -> None:
        raise NotImplementedError("todo fenwick")

    def __len__(self) -> int:
        raise NotImplementedError("todo len")

    def __getitem__(self, index: int) -> int:
        raise NotImplementedError("todo getitem")

    def __setitem__(self, index: int, value: int) -> None:
        raise NotImplementedError("todo setitem")

    def add(self, index: int, delta: int) -> None:
        raise NotImplementedError("todo add")

    def sum(self, lo: int, hi: int) -> int:
        """The sum of the values in [lo, hi)."""
        raise NotImplementedError("todo sum")

    def first_reaching(self, target: int) -> int:
        """The smallest p such that the values of [0, p] add up to the target, or -1."""
        raise NotImplementedError("todo first reaching")


class SparseMin:
    """The minimum of a range of fixed values in O(1)."""

    def __init__(self, values: Iterable[int]) -> None:
        raise NotImplementedError("todo sparse min")

    def min(self, lo: int, hi: int) -> int:
        """The minimum of [lo, hi), which cannot be empty."""
        raise NotImplementedError("todo min")


class MaxTree:
    """Changes of one value, and the maximum of a range and its first position, in O(log n)."""

    def __init__(self, values: Iterable[int]) -> None:
        raise NotImplementedError("todo max tree")

    def __setitem__(self, index: int, value: int) -> None:
        raise NotImplementedError("todo setitem")

    def max(self, lo: int, hi: int) -> int:
        """The maximum of [lo, hi), which cannot be empty."""
        raise NotImplementedError("todo max")

    def arg_max(self, lo: int, hi: int) -> int:
        """The first position of the maximum of [lo, hi)."""
        raise NotImplementedError("todo arg max")
