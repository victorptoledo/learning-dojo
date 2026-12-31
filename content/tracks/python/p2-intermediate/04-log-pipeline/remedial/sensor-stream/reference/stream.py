"""Lazy steps over a stream of temperature readings."""

from collections import deque
from collections.abc import Iterable, Iterator


def readings(lines: Iterable[str]) -> Iterator[float]:
    """A float for each line that holds one."""
    for line in lines:
        try:
            value = float(line)
        except ValueError:
            continue
        yield value


def changes(values: Iterable[float]) -> Iterator[float]:
    """The values that differ from the one just before them."""
    previous = object()  # equal to no reading
    for value in values:
        if value != previous:
            yield value
        previous = value


def windows(values: Iterable[float], size: int) -> Iterator[tuple[float, ...]]:
    """Every run of `size` neighbouring values."""
    if size < 1:
        raise ValueError("size must be at least 1")
    return _windows(values, size)


def _windows(values: Iterable[float], size: int) -> Iterator[tuple[float, ...]]:
    window: deque[float] = deque(maxlen=size)
    for value in values:
        window.append(value)
        if len(window) == size:
            yield tuple(window)
