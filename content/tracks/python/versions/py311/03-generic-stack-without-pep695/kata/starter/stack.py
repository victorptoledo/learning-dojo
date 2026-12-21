"""A generic stack and helpers for Python 3.11: no type parameter lists, no itertools.batched."""

from collections.abc import Iterable, Iterator
from typing import Generic, Self, TypeVar

T = TypeVar("T")
D = TypeVar("D")


class Stack(Generic[T]):
    """Last in, first out."""

    def __init__(self) -> None:
        self._items: list[T] = []

    def push(self, item: T) -> None:
        raise NotImplementedError("todo: write push()")

    def pop(self) -> T:
        raise NotImplementedError("todo: write pop()")

    def peek(self) -> T:
        raise NotImplementedError("todo: write peek()")

    def __len__(self) -> int:
        raise NotImplementedError("todo: write __len__()")

    def __iter__(self) -> Iterator[T]:
        raise NotImplementedError("todo: write __iter__()")

    @classmethod
    def from_items(cls, items: Iterable[T]) -> Self:
        raise NotImplementedError("todo: write from_items()")


def first_or(items: Iterable[T], default: D) -> T | D:
    """The first item, or default when there is none."""
    raise NotImplementedError("todo: write first_or()")


def chunks(items: list[T], size: int) -> list[tuple[T, ...]]:
    """Tuples of size items; the last one may be shorter."""
    raise NotImplementedError("todo: write chunks()")
