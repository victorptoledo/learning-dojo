import operator
from collections.abc import Callable, Iterable


class MinHeap[T]:
    """A binary min-heap stored in a list."""

    def __init__(self, less: Callable[[T, T], bool] = operator.lt) -> None:
        self._items: list[T] = []
        self._less = less

    @classmethod
    def heapify(cls, items: Iterable[T], less: Callable[[T, T], bool] = operator.lt) -> MinHeap[T]:
        """A heap of all the items, built bottom-up in O(n)."""
        heap = cls(less)
        heap._items = list(items)
        for i in reversed(range(len(heap._items) // 2)):
            heap._sift_down(i)
        return heap

    def __len__(self) -> int:
        return len(self._items)

    def add(self, item: T) -> None:
        items = self._items
        items.append(item)
        i = len(items) - 1
        while i > 0:
            parent = (i - 1) // 2
            if not self._less(item, items[parent]):
                break
            items[i] = items[parent]
            i = parent
        items[i] = item

    def peek(self) -> T:
        """The smallest item."""
        if not self._items:
            raise IndexError("the heap is empty")
        return self._items[0]

    def poll(self) -> T:
        """Removes and returns the smallest item."""
        top = self.peek()
        last = self._items.pop()
        if self._items:
            self._items[0] = last
            self._sift_down(0)
        return top

    def _sift_down(self, i: int) -> None:
        items, less = self._items, self._less
        item, size = items[i], len(items)
        while (child := 2 * i + 1) < size:
            if child + 1 < size and less(items[child + 1], items[child]):
                child += 1
            if not less(items[child], item):
                break
            items[i] = items[child]
            i = child
        items[i] = item
