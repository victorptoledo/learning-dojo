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
        self._items.append(item)

    def pop(self) -> T:
        if not self._items:
            raise IndexError("pop from an empty stack")
        return self._items.pop()

    def peek(self) -> T:
        if not self._items:
            raise IndexError("peek at an empty stack")
        return self._items[-1]

    def __len__(self) -> int:
        return len(self._items)

    def __iter__(self) -> Iterator[T]:
        return reversed(self._items)

    @classmethod
    def from_items(cls, items: Iterable[T]) -> Self:
        stack = cls()
        for item in items:
            stack.push(item)
        return stack


def first_or(items: Iterable[T], default: D) -> T | D:
    """The first item, or default when there is none."""
    for item in items:
        return item
    return default


def chunks(items: list[T], size: int) -> list[tuple[T, ...]]:
    """Tuples of size items; the last one may be shorter."""
    if size < 1:
        raise ValueError(f"size must be at least 1, was {size}")
    return [tuple(items[start:start + size]) for start in range(0, len(items), size)]
