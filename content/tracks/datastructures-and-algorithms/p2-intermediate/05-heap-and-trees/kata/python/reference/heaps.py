"""Problems solved with your MinHeap."""

from collections.abc import Iterable, Sequence

from min_heap import MinHeap


def largest(values: Iterable[int], k: int) -> list[int]:
    """The k largest values, largest first."""
    if k <= 0:
        return []
    heap = MinHeap[int]()  # the k largest so far
    for value in values:
        if len(heap) < k:
            heap.add(value)
        elif value > heap.peek():  # it beats the smallest of the k
            heap.poll()
            heap.add(value)
    return [heap.poll() for _ in range(len(heap))][::-1]


def merge_sorted(lists: Iterable[Sequence[int]]) -> list[int]:
    """All the values of the sorted lists in one sorted list."""
    # a cursor is (current value, list, index); only the value decides the order
    cursors = [(values[0], values, 0) for values in lists if values]
    heap = MinHeap.heapify(cursors, less=lambda a, b: a[0] < b[0])
    merged: list[int] = []
    while heap:
        value, values, i = heap.poll()
        merged.append(value)
        if i + 1 < len(values):
            heap.add((values[i + 1], values, i + 1))
    return merged
