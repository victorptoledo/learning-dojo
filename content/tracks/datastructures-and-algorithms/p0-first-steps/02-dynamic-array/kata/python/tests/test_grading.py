import random

import pytest
from dynamic_array import DynamicArray
from time_limit import time_limit


def test_random_operations_match_a_list():
    rng = random.Random(7)
    expected: list[int] = []
    actual = DynamicArray[int]()
    for step in range(20_000):
        op = rng.randrange(6)
        if op <= 1 or not expected:
            expected.append(step)
            actual.append(step)
        elif op == 2:
            i = rng.randrange(len(expected) + 1)
            expected.insert(i, step)
            actual.insert(i, step)
        elif op == 3:
            i = rng.randrange(len(expected))
            assert actual.pop(i) == expected.pop(i)
        elif op == 4:
            assert actual.pop() == expected.pop()
        else:
            i = rng.randrange(len(expected))
            expected[i] = actual[i] = -step
        assert len(actual) == len(expected)
    assert list(actual) == expected
    assert [actual[i] for i in range(len(expected))] == expected


def test_bad_indexes_and_an_empty_pop_raise():
    letters = DynamicArray[str | None]()
    with pytest.raises(IndexError):
        letters.pop()
    with pytest.raises(IndexError):
        letters[0]
    with pytest.raises(IndexError):
        letters.insert(1, "x")
    letters.insert(0, "a")
    for bad in (1, -1):
        with pytest.raises(IndexError):
            letters[bad]
        with pytest.raises(IndexError):
            letters[bad] = "b"
        with pytest.raises(IndexError):
            letters.pop(bad)
    with pytest.raises(IndexError):
        letters.insert(-1, "b")
    letters.append(None)
    assert list(letters) == ["a", None]


def test_capacity_grows_geometrically():
    numbers = DynamicArray[int]()
    capacities = [numbers.capacity]
    for i in range(1_000_000):
        numbers.append(i)
        if numbers.capacity != capacities[-1]:
            capacities.append(numbers.capacity)
            assert numbers.capacity >= len(numbers)
    assert capacities == [4 << i for i in range(19)], "4, doubled until a million fit"


def test_shrinks_exactly_at_a_quarter_and_never_below_four():
    numbers = DynamicArray[int]()
    for i in range(64):
        numbers.append(i)
    assert numbers.capacity == 64
    while len(numbers) > 17:
        numbers.pop()
    assert numbers.capacity == 64, "17 of 64 is above a quarter"
    numbers.pop()
    assert numbers.capacity == 32, "16 of 64 is a quarter"
    while numbers:
        numbers.pop(0)
    assert numbers.capacity == 4


def test_adding_and_removing_at_a_boundary_does_not_thrash():
    numbers = DynamicArray[int]()
    for i in range(1024):
        numbers.append(i)
    changes, last = 0, numbers.capacity
    for i in range(50_000):
        numbers.append(i)
        numbers.pop()
        changes += numbers.capacity != last
        last = numbers.capacity
    assert changes <= 2


def test_a_million_appends_and_removals_are_fast():
    numbers = DynamicArray[int]()
    with time_limit(6):
        for _ in range(1_000_000):
            numbers.append(1)
        for _ in range(1_000_000):
            numbers.pop()
    assert len(numbers) == 0
