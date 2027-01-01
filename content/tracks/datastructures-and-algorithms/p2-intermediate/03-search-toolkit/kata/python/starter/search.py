"""Binary search, partitioning, merge sort and backtracking. Never modifies its inputs."""

from collections.abc import Sequence


def lower_bound(ordered: Sequence[int], target: int) -> int:
    """The first index whose value is at least the target."""
    raise NotImplementedError("todo lower bound")


def search_rotated(rotated: Sequence[int], target: int) -> int:
    """The index of the target in a rotated ascending list, or -1."""
    raise NotImplementedError("todo search rotated")


def min_ship_capacity(weights: Sequence[int], days: int) -> int:
    """The smallest capacity that ships everything, in order, within the days."""
    raise NotImplementedError("todo min ship capacity")


def kth_smallest(values: Sequence[int], k: int) -> int:
    """The k-th smallest value, with k from 1."""
    raise NotImplementedError("todo kth smallest")


def count_inversions(values: Sequence[int]) -> int:
    """The number of pairs in the wrong order."""
    raise NotImplementedError("todo count inversions")


def combination_sum(candidates: Sequence[int], target: int) -> list[list[int]]:
    """Every combination of candidates, with repetition, that sums to the target."""
    raise NotImplementedError("todo combination sum")
