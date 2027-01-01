import operator
from collections.abc import Callable, Iterable


class MinHeap[T]:
    """A binary min-heap stored in a list."""

    def __init__(self, less: Callable[[T, T], bool] = operator.lt) -> None:
        raise NotImplementedError("todo min heap")

    @classmethod
    def heapify(cls, items: Iterable[T], less: Callable[[T, T], bool] = operator.lt) -> MinHeap[T]:
        """A heap of all the items, built bottom-up in O(n)."""
        raise NotImplementedError("todo heapify")

    def __len__(self) -> int:
        raise NotImplementedError("todo len")

    def add(self, item: T) -> None:
        raise NotImplementedError("todo add")

    def peek(self) -> T:
        """The smallest item."""
        raise NotImplementedError("todo peek")

    def poll(self) -> T:
        """Removes and returns the smallest item."""
        raise NotImplementedError("todo poll")
