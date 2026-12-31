"""Lazy steps over a stream of temperature readings."""

from collections.abc import Iterable, Iterator


def readings(lines: Iterable[str]) -> Iterator[float]:
    """A float for each line that holds one."""
    raise NotImplementedError("todo: write readings()")


def changes(values: Iterable[float]) -> Iterator[float]:
    """The values that differ from the one just before them."""
    raise NotImplementedError("todo: write changes()")


def windows(values: Iterable[float], size: int) -> Iterator[tuple[float, ...]]:
    """Every run of `size` neighbouring values."""
    raise NotImplementedError("todo: write windows()")
