"""Linear-time techniques on lists and strings."""

from collections.abc import Sequence


def pair_with_sum(ordered: Sequence[int], target: int) -> tuple[int, int] | None:
    """The outermost pair of indexes whose values sum to the target."""
    raise NotImplementedError("todo pair with sum")


def longest_unique_run(text: str) -> int:
    """The length of the longest substring with no repeated character."""
    raise NotImplementedError("todo longest unique run")


def next_greater(values: Sequence[int]) -> list[int]:
    """For every index, the first greater value to its right, or -1."""
    raise NotImplementedError("todo next greater")


def balanced(text: str) -> bool:
    """Whether the brackets are balanced and properly nested."""
    raise NotImplementedError("todo balanced")


def count_subarrays_with_sum(values: Sequence[int], k: int) -> int:
    """How many contiguous, non-empty subarrays sum to exactly k."""
    raise NotImplementedError("todo count subarrays with sum")


def shortest_window_with_sum(positives: Sequence[int], at_least: int) -> int:
    """The length of the shortest subarray with a sum of at least this, or 0."""
    raise NotImplementedError("todo shortest window with sum")
