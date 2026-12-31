"""Classic dynamic programming problems."""

from collections.abc import Sequence, Set

MOD = 1_000_000_007


def grid_paths(blocked: Sequence[Sequence[bool]]) -> int:
    """The number of paths, right or down, from corner to corner, modulo MOD."""
    raise NotImplementedError("todo grid paths")


def edit_distance(a: str, b: str) -> int:
    """The fewest insertions, deletions and substitutions that turn a into b."""
    raise NotImplementedError("todo edit distance")


def longest_increasing_subsequence(values: Sequence[int]) -> int:
    """The length of the longest strictly increasing subsequence."""
    raise NotImplementedError("todo longest increasing subsequence")


def knapsack(weights: Sequence[int], values: Sequence[int], capacity: int) -> int:
    """The largest total value within the capacity, each item at most once."""
    raise NotImplementedError("todo knapsack")


def min_coins(coins: Sequence[int], amount: int) -> int:
    """The fewest coins that sum to the amount, or -1."""
    raise NotImplementedError("todo min coins")


def word_break(text: str, words: Set[str]) -> bool:
    """Whether the text can be split into words."""
    raise NotImplementedError("todo word break")
