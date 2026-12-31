import heapq
import random

import pytest
from heaps import largest, merge_sorted
from min_heap import MinHeap
from time_limit import time_limit

LIMIT = 5


def test_random_operations_match_heapq():
    rng = random.Random(8)
    expected: list[int] = []
    heap = MinHeap[int]()
    for _ in range(30_000):
        if rng.randrange(3) or not expected:
            value = rng.randrange(100)
            heapq.heappush(expected, value)
            heap.add(value)
        else:
            assert heap.poll() == heapq.heappop(expected)
        assert len(heap) == len(expected)
        if expected:
            assert heap.peek() == expected[0]


def test_an_empty_heap_raises_and_less_decides_the_order():
    heap = MinHeap[str](less=lambda a, b: len(a) > len(b))
    with pytest.raises(IndexError):
        heap.peek()
    with pytest.raises(IndexError):
        heap.poll()
    for item in ("a", "ccc", "bb"):
        heap.add(item)
    assert [heap.poll() for _ in range(3)] == ["ccc", "bb", "a"], "the longest first"


def test_heapify_builds_a_valid_heap_in_linear_comparisons():
    comparisons = 0

    def counting(a, b):
        nonlocal comparisons
        comparisons += 1
        return a < b

    size = 100_000
    descending = list(range(size, 0, -1))
    heap = MinHeap.heapify(descending, counting)
    assert comparisons < 3 * size, "comparisons to build the heap"
    assert descending[0] == size, "the input must not change"
    assert len(heap) == size
    assert [heap.poll() for _ in range(1_000)] == list(range(1, 1_001))
    assert len(MinHeap.heapify([])) == 0


def test_a_hundred_thousand_adds_and_polls_are_fast():
    rng = random.Random(9)
    values = [rng.randrange(10**9) for _ in range(100_000)]
    heap = MinHeap[int]()
    with time_limit(LIMIT):
        for value in values:
            heap.add(value)
        assert [heap.poll() for _ in values] == sorted(values)


def test_largest_values_come_largest_first():
    rng = random.Random(10)
    for _ in range(300):
        values, k = rng.choices(range(-50, 50), k=rng.randrange(20)), rng.randrange(25)
        before = values.copy()
        assert largest(values, k) == sorted(values, reverse=True)[:k], (values, k)
        assert values == before
    big = [rng.random() for _ in range(500_000)]
    with time_limit(LIMIT):
        assert largest(big, 10) == heapq.nlargest(10, big)


def test_merge_sorted_merges_everything():
    rng = random.Random(12)
    lists = [sorted(rng.choices(range(-1_000, 1_000), k=rng.randrange(400))) for _ in range(300)]
    with time_limit(LIMIT):
        assert merge_sorted([*lists, []]) == sorted(value for values in lists for value in values)
    assert merge_sorted([]) == []
