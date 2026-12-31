"""Binary search, partitioning, merge sort and backtracking. Never modifies its inputs."""

import random
from collections.abc import Sequence


def lower_bound(ordered: Sequence[int], target: int) -> int:
    """The first index whose value is at least the target."""
    lo, hi = 0, len(ordered)  # the answer is in [lo, hi]
    while lo < hi:
        mid = (lo + hi) // 2
        if ordered[mid] < target:
            lo = mid + 1
        else:
            hi = mid
    return lo


def search_rotated(rotated: Sequence[int], target: int) -> int:
    """The index of the target in a rotated ascending list, or -1."""
    lo, hi = 0, len(rotated) - 1
    while lo <= hi:
        mid = (lo + hi) // 2
        if rotated[mid] == target:
            return mid
        if rotated[lo] <= rotated[mid]:  # the left half is sorted
            in_left = rotated[lo] <= target < rotated[mid]
        else:  # the right half is sorted
            in_left = not rotated[mid] < target <= rotated[hi]
        if in_left:
            hi = mid - 1
        else:
            lo = mid + 1
    return -1


def min_ship_capacity(weights: Sequence[int], days: int) -> int:
    """The smallest capacity that ships everything, in order, within the days."""
    if days < 1:
        raise ValueError("at least one day is needed")
    lo, hi = max(weights, default=0), sum(weights)
    while lo < hi:
        mid = (lo + hi) // 2
        if _days_needed(weights, mid) <= days:
            hi = mid
        else:
            lo = mid + 1
    return lo


def kth_smallest(values: Sequence[int], k: int) -> int:
    """The k-th smallest value, with k from 1."""
    if not 1 <= k <= len(values):
        raise ValueError(f"k is not in 1..{len(values)}: {k}")
    while True:
        pivot = random.choice(values)
        less = [value for value in values if value < pivot]
        greater = [value for value in values if value > pivot]
        not_greater = len(values) - len(greater)
        if k <= len(less):
            values = less
        elif k > not_greater:
            values = greater
            k -= not_greater
        else:
            return pivot


def count_inversions(values: Sequence[int]) -> int:
    """The number of pairs in the wrong order."""
    return _sort_and_count(list(values))[1]


def combination_sum(candidates: Sequence[int], target: int) -> list[list[int]]:
    """Every combination of candidates, with repetition, that sums to the target."""
    ordered = sorted(candidates)
    found: list[list[int]] = []
    chosen: list[int] = []

    def backtrack(start: int, left: int) -> None:
        if left == 0:
            found.append(chosen.copy())
            return
        for i in range(start, len(ordered)):
            if ordered[i] > left:
                break
            chosen.append(ordered[i])
            backtrack(i, left - ordered[i])  # i, not i + 1: a value can be used again
            chosen.pop()  # undo the choice

    backtrack(0, target)
    return found


def _days_needed(weights: Sequence[int], capacity: int) -> int:
    days, load = 1, 0
    for weight in weights:
        load += weight
        if load > capacity:
            days += 1
            load = weight
    return days


def _sort_and_count(values: list[int]) -> tuple[list[int], int]:
    if len(values) < 2:
        return values, 0
    mid = len(values) // 2
    left, in_left = _sort_and_count(values[:mid])
    right, in_right = _sort_and_count(values[mid:])
    merged, count, i = [], in_left + in_right, 0
    for value in right:
        while i < mid and left[i] <= value:
            merged.append(left[i])
            i += 1
        count += mid - i  # the value jumps over everything left in the left half
        merged.append(value)
    merged += left[i:]
    return merged, count
