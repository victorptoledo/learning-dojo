import random

import pytest
from sequences import (
    balanced,
    count_subarrays_with_sum,
    longest_unique_run,
    next_greater,
    pair_with_sum,
    shortest_window_with_sum,
)
from time_limit import time_limit

BIG = 200_000
LIMIT = 3


def subarrays(values):
    """Every contiguous, non-empty subarray: slow, but obviously right."""
    size = len(values)
    return [values[i:j] for i in range(size) for j in range(i + 1, size + 1)]


def random_list(rng, low, high, most=11):
    return [rng.randint(low, high) for _ in range(rng.randint(0, most))]


# ---- small inputs against slow answers ----


def test_pair_with_sum_matches_on_small_random_inputs():
    rng = random.Random(1)
    for _ in range(500):
        values = sorted(random_list(rng, -10, 9))
        target = rng.randint(-15, 14)
        size = len(values)
        pairs = [(i, j) for i in range(size) for j in range(size - 1, i, -1)]
        expected = next((p for p in pairs if values[p[0]] + values[p[1]] == target), None)
        assert pair_with_sum(values, target) == expected, (values, target)
    assert pair_with_sum([], 3) is None
    assert pair_with_sum([4], 8) is None


def test_longest_unique_run_matches_on_small_random_inputs():
    rng = random.Random(2)
    for text, expected in [("", 0), ("aaaa", 1), ("pwwkew", 3), ("abba", 2)]:
        assert longest_unique_run(text) == expected, text
    for _ in range(500):
        text = "".join(rng.choices("abcde", k=rng.randint(0, 14)))
        expected = max((len(s) for s in subarrays(text) if len(set(s)) == len(s)), default=0)
        assert longest_unique_run(text) == expected, text


def test_next_greater_matches_on_small_random_inputs():
    rng = random.Random(3)
    for _ in range(500):
        values = random_list(rng, 0, 5)
        expected = [next((w for w in values[i:] if w > v), -1) for i, v in enumerate(values)]
        assert next_greater(values) == expected, values


@pytest.mark.parametrize("text", ["", "no brackets at all", "{[()()]}([])"])
def test_balanced(text):
    assert balanced(text) is True


@pytest.mark.parametrize("text", ["((", "))", "(]", "([)]", "}{", "a(b)c)"])
def test_not_balanced(text):
    assert balanced(text) is False


def test_subarray_sums_match_on_small_random_inputs():
    rng = random.Random(4)
    assert count_subarrays_with_sum([3, -3, 3, -3], 0) == 4
    assert count_subarrays_with_sum([], 0) == 0
    for _ in range(500):
        values, k = random_list(rng, -3, 3), rng.randint(-3, 3)
        expected = sum(sum(s) == k for s in subarrays(values))
        assert count_subarrays_with_sum(values, k) == expected, (values, k)


def test_shortest_window_matches_on_small_random_inputs():
    rng = random.Random(5)
    assert shortest_window_with_sum([1, 1, 1], 10) == 0
    assert shortest_window_with_sum([1, 9, 1], 9) == 1
    for _ in range(500):
        values, at_least = random_list(rng, 1, 7), rng.randint(1, 30)
        expected = min((len(s) for s in subarrays(values) if sum(s) >= at_least), default=0)
        assert shortest_window_with_sum(values, at_least) == expected, (values, at_least)


# ---- large inputs: only linear answers finish in time ----


def test_large_pair_with_sum_is_linear():
    evens = list(range(0, 2 * BIG, 2))
    with time_limit(LIMIT):
        assert pair_with_sum(evens, 1) is None, "every sum is even"
        assert pair_with_sum(evens, 4 * BIG - 6) == (BIG - 2, BIG - 1)


def test_large_unique_run_is_linear():
    with time_limit(LIMIT):
        assert longest_unique_run("".join(chr(65 + i % 50) for i in range(BIG))) == 50
        assert longest_unique_run("".join(chr(0x100 + i) for i in range(50_000))) == 50_000


def test_large_next_greater_is_linear():
    decreasing = [*range(BIG, 1, -1), BIG + 1]
    with time_limit(LIMIT):
        assert next_greater(decreasing) == [BIG + 1] * (BIG - 1) + [-1]


def test_large_balanced_is_linear():
    with time_limit(LIMIT):
        assert balanced("([{" * BIG + "}])" * BIG)


def test_large_subarray_count_is_linear():
    with time_limit(LIMIT):
        assert count_subarrays_with_sum([0] * BIG, 0) == BIG * (BIG + 1) // 2


def test_large_shortest_window_is_linear():
    ones = [1] * (BIG - 1) + [1_000]
    with time_limit(LIMIT):
        assert shortest_window_with_sum(ones, 1_000) == 1
        assert shortest_window_with_sum(ones, BIG // 2 + 999) == BIG // 2
