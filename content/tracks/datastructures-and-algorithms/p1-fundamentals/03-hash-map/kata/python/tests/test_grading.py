import random
from dataclasses import dataclass

import pytest
from chained_hash_map import ChainedHashMap
from time_limit import time_limit


@dataclass(frozen=True)
class BadKey:
    """A key whose hash is always the same: only == tells two keys apart."""

    id: int

    def __hash__(self) -> int:
        return 42


def test_random_operations_match_a_dict():
    rng = random.Random(11)
    expected: dict[str, int] = {}
    actual = ChainedHashMap[str, int]()
    for step in range(50_000):
        key = f"k{rng.randrange(5_000)}"
        op = rng.randrange(4)
        if op <= 1:
            assert actual.put(key, step) == expected.get(key)
            expected[key] = step
        elif op == 2:
            assert actual.remove(key) == expected.pop(key, None)
        else:
            assert actual.get(key) == expected.get(key)
            assert (key in actual) == (key in expected)
        assert len(actual) == len(expected)
    assert sorted(actual.keys()) == sorted(expected)


def test_none_keys_are_refused_and_none_values_are_kept():
    letters = ChainedHashMap[str, str | None]()
    for call in (
        lambda: letters.put(None, "x"),
        lambda: letters.get(None),
        lambda: letters.remove(None),
    ):
        with pytest.raises(ValueError):
            call()
    assert len(letters) == 0
    assert letters.put("k", None) is None
    assert "k" in letters
    assert letters.get("k") is None
    assert "other" not in letters
    assert letters.remove("other") is None
    assert len(letters) == 1


def test_colliding_hashes_are_told_apart_by_equality():
    numbers = ChainedHashMap[BadKey, int]()
    for i in range(1_000):
        numbers.put(BadKey(i), i)
    assert len(numbers) == 1_000
    assert numbers.longest_chain() == 1_000, "every key shares one bucket"
    for i in range(0, 1_000, 7):
        assert numbers.get(BadKey(i)) == i
    for i in (10, 0, 999):  # in the middle and at both ends of the chain
        assert numbers.remove(BadKey(i)) == i
        assert numbers.get(BadKey(i)) is None
    assert len(numbers) == 997


def test_the_table_doubles_at_a_load_factor_of_three_quarters():
    numbers = ChainedHashMap[int, int]()
    for i in range(1, 13):
        numbers.put(i, i)
    assert numbers.bucket_count() == 16, "12 of 16 is exactly 0.75"
    numbers.put(13, 13)
    assert numbers.bucket_count() == 32
    numbers.put(13, 14)
    assert len(numbers) == 13, "replacing does not add"
    for i in range(100_000):
        numbers.put(1_000 + i, i)
        assert len(numbers) <= numbers.bucket_count() * 0.75
    assert numbers.bucket_count() == 262_144


def test_keys_that_differ_only_in_high_bits_are_spread():
    numbers = ChainedHashMap[int, int]()
    with time_limit(5):
        for i in range(65_536):
            numbers.put(i << 16, i)
        for i in range(65_536):
            assert numbers.get(i << 16) == i
    assert numbers.longest_chain() <= 16


def test_hundreds_of_thousands_of_operations_are_fast():
    numbers = ChainedHashMap[int, int]()
    with time_limit(5):
        for i in range(200_000):
            numbers.put(i * 31, i)
        assert sum(numbers.get(i * 31) for i in range(200_000)) == 19_999_900_000
