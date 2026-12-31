import random
from itertools import combinations, permutations

import pytest
from greedy_bits import (
    max_non_overlapping,
    min_arrows,
    min_assignment_cost,
    min_rooms,
    next_same_bit_count,
    remove_k_digits,
    single_number,
)
from time_limit import time_limit

LIMIT = 6


def random_intervals(rng, count, span, shortest):
    starts = [rng.randint(-span, span) for _ in range(count)]
    return [(start, start + rng.randint(shortest, span // 2)) for start in starts]


def subsets(items):
    """Every subset, the small ones first."""
    return (chosen for size in range(len(items) + 1) for chosen in combinations(items, size))


def test_max_non_overlapping_matches_brute_force():
    rng = random.Random(11)

    def disjoint(intervals):
        return all(a[1] <= b[0] or b[1] <= a[0] for a, b in combinations(intervals, 2))

    for _ in range(300):
        intervals = random_intervals(rng, rng.randrange(9), 10, shortest=1)
        expected = max(len(chosen) for chosen in subsets(intervals) if disjoint(chosen))
        assert max_non_overlapping(intervals) == expected, intervals
    assert max_non_overlapping([]) == 0
    assert max_non_overlapping([(1, 2), (2, 3), (3, 4)]) == 3
    assert max_non_overlapping([(-(10**30), 0), (0, 10**30)]) == 2


def test_min_rooms_matches_brute_force():
    rng = random.Random(12)
    for _ in range(1_000):
        meetings = random_intervals(rng, rng.randrange(12), 15, shortest=1)
        busy = [sum(a <= start < b for a, b in meetings) for start, _ in meetings]
        assert min_rooms(meetings) == max(busy, default=0), meetings
    assert min_rooms([]) == 0
    assert min_rooms([(9, 10), (10, 11), (8, 9)]) == 1


def test_min_arrows_matches_brute_force():
    rng = random.Random(13)

    def burst(arrows, balloons):
        return all(any(a <= x <= b for x in arrows) for a, b in balloons)

    for _ in range(300):
        balloons = random_intervals(rng, rng.randrange(9), 10, shortest=0)
        ends = [end for _, end in balloons]  # an arrow can always move right to an end
        expected = next(len(arrows) for arrows in subsets(ends) if burst(arrows, balloons))
        assert min_arrows(balloons) == expected, balloons
    assert min_arrows([(1, 2), (2, 3)]) == 1
    assert min_arrows([(4, 4)]) == 1
    assert min_arrows([(-(10**30), -(10**30)), (10**30, 10**30)]) == 2


def test_remove_k_digits_matches_brute_force():
    rng = random.Random(14)
    for _ in range(600):
        number = "".join(rng.choices(rng.choice(("012", "0123456789")), k=rng.randint(1, 9)))
        k = rng.randint(0, len(number))
        left = combinations(number, len(number) - k)
        expected = str(min(int("0" + "".join(digits)) for digits in left))
        assert remove_k_digits(number, k) == expected, (number, k)
    assert remove_k_digits("", 0) == "0"
    assert remove_k_digits("12345", 0) == "12345"
    assert remove_k_digits("100", 1) == "0"


def test_single_number():
    rng = random.Random(15)
    for _ in range(300):
        single, *pairs = rng.sample(range(-500, 500), rng.randint(1, 30))
        values = [single, *pairs, *pairs]
        rng.shuffle(values)
        assert single_number(values) == single, values
    assert single_number(iter([7, 1 << 80, 7])) == 1 << 80


def test_next_same_bit_count():
    for x in range(1, 5_000):
        expected = x + 1
        while expected.bit_count() != x.bit_count():
            expected += 1
        assert next_same_bit_count(x) == expected, x
    assert next_same_bit_count(2**62 - 1) == 2**62 + 2**61 - 1
    assert next_same_bit_count(2**200) == 2**201
    for bad in (0, -8):
        with pytest.raises(ValueError):
            next_same_bit_count(bad)


def test_assignment_matches_brute_force():
    rng = random.Random(16)
    for _ in range(150):
        n = rng.randrange(7)
        top = rng.choice((10, 1_000_000))
        cost = [[rng.randint(0, top) for _ in range(n)] for _ in range(n)]
        orders = permutations(range(n))
        expected = min(sum(cost[w][job] for w, job in enumerate(jobs)) for jobs in orders)
        assert min_assignment_cost(cost) == expected, cost


def test_bad_arguments_are_refused():
    for ask in (
        lambda: max_non_overlapping([(3, 3)]),
        lambda: min_rooms([(5, 1)]),
        lambda: min_rooms([(1, 2), (2, 2)]),
        lambda: min_arrows([(2, 1)]),
        lambda: remove_k_digits("12a", 1),
        lambda: remove_k_digits("1٣", 1),
        lambda: remove_k_digits("1a2", 1),
        lambda: remove_k_digits("-12", 1),
        lambda: remove_k_digits("12", 3),
        lambda: remove_k_digits("12", -1),
        lambda: min_assignment_cost([[1, 2]]),
        lambda: min_assignment_cost([[1, 2], [1]]),
        lambda: min_assignment_cost([[0] * 17] * 17),
    ):
        with pytest.raises(ValueError):
            ask()


def test_arguments_are_not_changed():
    intervals = [(5, 9), (1, 3), (2, 6)]
    max_non_overlapping(intervals)
    min_rooms(intervals)
    min_arrows(intervals)
    assert intervals == [(5, 9), (1, 3), (2, 6)]


# ---- scale ----


def test_large_intervals_and_digits():
    rng = random.Random(17)
    intervals = random_intervals(rng, 100_000, 10**9, shortest=1)
    number = "".join(rng.choices("0123456789", k=400_000))
    with time_limit(LIMIT):
        assert max_non_overlapping(intervals) == min_arrows([(a, b - 1) for a, b in intervals])
        assert min_rooms(intervals) > 10_000
        assert len(remove_k_digits(number, 200_000)) <= 200_000
        assert remove_k_digits("9" * 200_000 + "1" * 200_000, 200_000) == "1" * 200_000


def test_sixteen_workers_need_a_dp_over_subsets():
    rng = random.Random(18)
    diagonal = [[0 if worker == job else 1_000_000 for job in range(16)] for worker in range(16)]
    cost = [[rng.randint(1, 1_000_000) for _ in range(16)] for _ in range(16)]
    with time_limit(LIMIT):
        assert min_assignment_cost(diagonal) == 0
        # the same matrix with workers and jobs swapped has the same answer
        assert min_assignment_cost(cost) == min_assignment_cost([*zip(*cost, strict=True)])
