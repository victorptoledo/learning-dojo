"""Classic dynamic programming problems."""

from bisect import bisect_left
from collections.abc import Sequence, Set

MOD = 1_000_000_007


def grid_paths(blocked: Sequence[Sequence[bool]]) -> int:
    """The number of paths, right or down, from corner to corner, modulo MOD."""
    row = [1] + [0] * (len(blocked[0]) - 1)  # as if we came into the start from above
    for walls in blocked:
        from_left = 0
        for c, wall in enumerate(walls):
            from_left = 0 if wall else (row[c] + from_left) % MOD
            row[c] = from_left
    return row[-1]


def edit_distance(a: str, b: str) -> int:
    """The fewest insertions, deletions and substitutions that turn a into b."""
    if len(a) < len(b):
        a, b = b, a
    previous = list(range(len(b) + 1))
    for i, x in enumerate(a, start=1):
        current = [i]
        for j, y in enumerate(b):
            substitute = previous[j] + (x != y)
            current.append(min(substitute, previous[j + 1] + 1, current[j] + 1))
        previous = current
    return previous[-1]


def longest_increasing_subsequence(values: Sequence[int]) -> int:
    """The length of the longest strictly increasing subsequence."""
    tails: list[int] = []  # tails[k]: the smallest end of an increasing run of length k + 1
    for value in values:
        i = bisect_left(tails, value)  # the first tail >= value
        tails[i : i + 1] = [value]  # replaces it, or extends the list at the end
    return len(tails)


def knapsack(weights: Sequence[int], values: Sequence[int], capacity: int) -> int:
    """The largest total value within the capacity, each item at most once."""
    best = [0] * (capacity + 1)
    for weight, value in zip(weights, values, strict=True):
        for c in range(capacity, weight - 1, -1):  # high to low: each item once
            best[c] = max(best[c], best[c - weight] + value)
    return best[capacity]


def min_coins(coins: Sequence[int], amount: int) -> int:
    """The fewest coins that sum to the amount, or -1."""
    unreachable = amount + 1  # more coins than any real answer
    fewest = [0] + [unreachable] * amount
    for coin in coins:
        for a in range(coin, amount + 1):  # low to high: each coin many times
            fewest[a] = min(fewest[a], fewest[a - coin] + 1)
    return -1 if fewest[amount] == unreachable else fewest[amount]


def word_break(text: str, words: Set[str]) -> bool:
    """Whether the text can be split into words."""
    longest = max(map(len, words), default=0)
    can = [True]  # can[i]: the first i characters can be split
    for end in range(1, len(text) + 1):
        starts = range(max(0, end - longest), end)
        can.append(any(can[start] and text[start:end] in words for start in starts))
    return can[-1]
