"""Linear-time techniques on lists and strings."""

from collections import Counter
from collections.abc import Sequence


def pair_with_sum(ordered: Sequence[int], target: int) -> tuple[int, int] | None:
    """The outermost pair of indexes whose values sum to the target."""
    left, right = 0, len(ordered) - 1
    while left < right:
        total = ordered[left] + ordered[right]
        if total == target:
            return left, right
        if total < target:
            left += 1
        else:
            right -= 1
    return None


def longest_unique_run(text: str) -> int:
    """The length of the longest substring with no repeated character."""
    last_seen: dict[str, int] = {}
    best = start = 0
    for i, char in enumerate(text):
        start = max(start, last_seen.get(char, -1) + 1)
        last_seen[char] = i
        best = max(best, i - start + 1)
    return best


def next_greater(values: Sequence[int]) -> list[int]:
    """For every index, the first greater value to its right, or -1."""
    answer = [-1] * len(values)
    waiting: list[int] = []  # indexes; their values decrease from bottom to top
    for i, value in enumerate(values):
        while waiting and values[waiting[-1]] < value:
            answer[waiting.pop()] = value
        waiting.append(i)
    return answer


def balanced(text: str) -> bool:
    """Whether the brackets are balanced and properly nested."""
    partner = {")": "(", "]": "[", "}": "{"}
    expected: list[str] = []
    for char in text:
        if char in "([{":
            expected.append(char)
        elif char in partner and (not expected or expected.pop() != partner[char]):
            return False
    return not expected


def count_subarrays_with_sum(values: Sequence[int], k: int) -> int:
    """How many contiguous, non-empty subarrays sum to exactly k."""
    seen = Counter([0])
    prefix = count = 0
    for value in values:
        prefix += value
        count += seen[prefix - k]
        seen[prefix] += 1
    return count


def shortest_window_with_sum(positives: Sequence[int], at_least: int) -> int:
    """The length of the shortest subarray with a sum of at least this, or 0."""
    best = 0
    left = total = 0
    for right, value in enumerate(positives):
        total += value
        while total >= at_least and left <= right:
            length = right - left + 1
            best = min(best or length, length)
            total -= positives[left]
            left += 1
    return best
