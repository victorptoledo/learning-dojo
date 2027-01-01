from collections.abc import Iterable, Sequence

Interval = tuple[int, int]


def max_non_overlapping(intervals: Iterable[Interval]) -> int:
    """The most half-open intervals (start, end) that do not overlap."""
    raise NotImplementedError("todo max non-overlapping")


def min_rooms(meetings: Iterable[Interval]) -> int:
    """The fewest rooms that hold every half-open meeting (start, end)."""
    raise NotImplementedError("todo min rooms")


def min_arrows(balloons: Iterable[Interval]) -> int:
    """The fewest arrows that burst every closed balloon (x1, x2)."""
    raise NotImplementedError("todo min arrows")


def remove_k_digits(number: str, k: int) -> str:
    """The smallest number left after removing exactly k digits."""
    raise NotImplementedError("todo remove k digits")


def single_number(values: Iterable[int]) -> int:
    """The value that appears once when every other appears twice."""
    raise NotImplementedError("todo single number")


def next_same_bit_count(x: int) -> int:
    """The smallest int above x with the same number of 1 bits."""
    raise NotImplementedError("todo next same bit count")


def min_assignment_cost(cost: Sequence[Sequence[int]]) -> int:
    """The cheapest way to give n workers one of n jobs each, n at most 16."""
    raise NotImplementedError("todo min assignment cost")
