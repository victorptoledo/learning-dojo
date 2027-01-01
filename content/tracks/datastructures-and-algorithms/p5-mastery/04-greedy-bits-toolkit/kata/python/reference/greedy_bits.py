import math
from collections.abc import Iterable, Sequence
from functools import reduce
from operator import itemgetter, xor

Interval = tuple[int, int]


def max_non_overlapping(intervals: Iterable[Interval]) -> int:
    """The most half-open intervals (start, end) that do not overlap."""
    count = 0
    last_end = -math.inf
    for start, end in sorted(_checked(intervals), key=itemgetter(1)):
        if start >= last_end:
            count += 1
            last_end = end
    return count


def min_rooms(meetings: Iterable[Interval]) -> int:
    """The fewest rooms that hold every half-open meeting (start, end)."""
    checked = _checked(meetings)
    starts = sorted(start for start, _ in checked)
    ends = sorted(end for _, end in checked)
    rooms = 0  # a new one opens only when no meeting has ended
    ended = 0
    for start in starts:
        if ends[ended] <= start:
            ended += 1
        else:
            rooms += 1
    return rooms


def min_arrows(balloons: Iterable[Interval]) -> int:
    """The fewest arrows that burst every closed balloon (x1, x2)."""
    arrows = 0
    arrow = -math.inf
    for start, end in sorted(_checked(balloons, closed=True), key=itemgetter(1)):
        if start > arrow:
            arrows += 1
            arrow = end
    return arrows


def remove_k_digits(number: str, k: int) -> str:
    """The smallest number left after removing exactly k digits."""
    if not 0 <= k <= len(number):
        raise ValueError(f"cannot remove {k} of {len(number)} digits")
    if number.strip("0123456789"):
        raise ValueError("not a number")
    kept: list[str] = []
    keep = len(number) - k
    for digit in number:
        while k and kept and kept[-1] > digit:
            kept.pop()
            k -= 1
        kept.append(digit)
    return "".join(kept[:keep]).lstrip("0") or "0"


def single_number(values: Iterable[int]) -> int:
    """The value that appears once when every other appears twice."""
    return reduce(xor, values, 0)


def next_same_bit_count(x: int) -> int:
    """The smallest int above x with the same number of 1 bits."""
    if x <= 0:
        raise ValueError(f"{x} is not positive")
    lowest = x & -x  # the lowest 1 bit
    ripple = x + lowest  # carries the lowest block of 1s into the first 0 above it
    ones = ((x ^ ripple) >> 2) // lowest  # the 1s that must move back to the bottom
    return ripple | ones


def min_assignment_cost(cost: Sequence[Sequence[int]]) -> int:
    """The cheapest way to give n workers one of n jobs each, n at most 16."""
    n = len(cost)
    if n > 16 or any(len(row) != n for row in cost):
        raise ValueError("need a square matrix of at most 16 rows")
    best = [0] + [math.inf] * ((1 << n) - 1)  # per set of jobs that are taken
    for mask in range((1 << n) - 1):
        row = cost[mask.bit_count()]  # the next worker
        for job in range(n):
            if not mask >> job & 1:
                taken = mask | 1 << job
                best[taken] = min(best[taken], best[mask] + row[job])
    return best[-1]


def _checked(intervals: Iterable[Interval], *, closed: bool = False) -> list[Interval]:
    checked = list(intervals)
    for start, end in checked:
        if start > end or (start == end and not closed):
            raise ValueError(f"bad interval ({start}, {end})")
    return checked
