import random
from itertools import count, pairwise

import pytest
from search import (
    combination_sum,
    count_inversions,
    kth_smallest,
    lower_bound,
    min_ship_capacity,
    search_rotated,
)
from time_limit import time_limit

LIMIT = 4


def random_list(rng, low, high, most, least=0):
    return [rng.randint(low, high) for _ in range(rng.randint(least, most))]


def test_lower_bound_matches_a_scan():
    rng = random.Random(1)
    for _ in range(2_000):
        values, target = sorted(random_list(rng, 0, 7, 9)), rng.randint(-1, 8)
        assert lower_bound(values, target) == sum(v < target for v in values), (values, target)
    assert lower_bound([], 5) == 0


def test_lower_bound_is_logarithmic():
    big = range(10_000_000)  # a sequence too: it computes its values
    with time_limit(LIMIT):
        for target in range(9_950_000, 10_000_000):
            assert lower_bound(big, target) == target


def test_search_rotated_finds_every_value_at_every_rotation():
    for size in range(1, 13):
        for shift in range(size):
            values = [10 * ((i + shift) % size) for i in range(size)]
            assert [search_rotated(values, v) for v in values] == list(range(size)), values
            assert search_rotated(values, 5) == -1, values
            assert search_rotated(values, 1_000) == -1, values
    assert search_rotated([], 1) == -1


def test_search_rotated_is_logarithmic():
    size = 1_000_000
    values = [*range(size // 3, size), *range(size // 3)]
    with time_limit(LIMIT):
        for target in range(0, size, 20):
            assert values[search_rotated(values, target)] == target


def slow_ship(weights, days):
    for capacity in count(max(weights)):
        used, load = 1, 0
        for weight in weights:
            if load + weight > capacity:
                used, load = used + 1, 0
            load += weight
        if used <= days:
            return capacity


def test_ship_capacity_matches_trying_every_capacity():
    rng = random.Random(3)
    for _ in range(300):
        weights = random_list(rng, 1, 9, most=8, least=1)
        days = rng.randint(1, len(weights))
        assert min_ship_capacity(weights, days) == slow_ship(weights, days), (weights, days)
    with pytest.raises(ValueError):
        min_ship_capacity([1], 0)


def test_ship_capacity_searches_the_answer_not_every_capacity():
    weights = [10_000] * 50_000
    with time_limit(LIMIT):
        assert min_ship_capacity(weights, 2) == 250_000_000, "half the packages per day"
        assert min_ship_capacity(weights, 50_000) == 10_000


def test_kth_smallest_matches_sorting_and_leaves_the_input_alone():
    rng = random.Random(4)
    for _ in range(500):
        values = random_list(rng, -5, 4, most=15, least=1)
        before, k = values.copy(), rng.randint(1, len(values))
        assert kth_smallest(values, k) == sorted(values)[k - 1], (values, k)
        assert values == before, "the input must not change"
    for k in (0, 3):
        with pytest.raises(ValueError):
            kth_smallest([1, 2], k)


def test_kth_smallest_survives_sorted_and_repeated_inputs():
    size = 100_000
    with time_limit(LIMIT):
        for k in (1, size // 2, size):
            assert kth_smallest(list(range(size)), k) == k - 1
            assert kth_smallest([7] * size, k) == 7


def test_inversions_match_counting_pairs():
    rng = random.Random(5)
    for _ in range(500):
        values = random_list(rng, 0, 5, 19)
        before = values.copy()
        expected = sum(a > b for i, a in enumerate(values) for b in values[i:])
        assert count_inversions(values) == expected, values
        assert values == before, "the input must not change"


def test_inversions_are_counted_in_n_log_n():
    size = 100_000
    with time_limit(LIMIT):
        assert count_inversions(range(size, 0, -1)) == size * (size - 1) // 2


def number_of_ways(candidates, target):
    """How many combinations sum to the target, without listing them."""
    ways = [1] + [0] * target
    for candidate in candidates:
        for total in range(candidate, target + 1):
            ways[total] += ways[total - candidate]
    return ways[target]


@pytest.mark.parametrize(
    ("candidates", "target"),
    [([2, 3, 5], 8), ([7, 3, 2], 18), ([2], 7), ([4, 9, 6], 30), ([3, 5, 7, 11, 13], 60)],
)
def test_combinations_are_complete_valid_and_ordered(candidates, target):
    before = candidates.copy()
    result = combination_sum(candidates, target)
    assert candidates == before, "the input must not change"
    assert len(result) == number_of_ways(candidates, target)
    for combination in result:
        assert sum(combination) == target, combination
        assert set(combination) <= set(candidates), combination
        assert combination == sorted(combination), "non-decreasing"
    assert all(a < b for a, b in pairwise(result)), "lexicographic order, no duplicates"


def test_no_combination():
    assert combination_sum([4, 6], 7) == []
