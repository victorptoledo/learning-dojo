import math
import random
from itertools import combinations, pairwise, product

from dp import (
    MOD,
    edit_distance,
    grid_paths,
    knapsack,
    longest_increasing_subsequence,
    min_coins,
    word_break,
)
from time_limit import time_limit

LIMIT = 4

# ---- brute force references for small inputs ----


def slow_paths(blocked, r=0, c=0):
    if r == len(blocked) or c == len(blocked[0]) or blocked[r][c]:
        return 0
    if (r, c) == (len(blocked) - 1, len(blocked[0]) - 1):
        return 1
    return slow_paths(blocked, r + 1, c) + slow_paths(blocked, r, c + 1)


def slow_edit(a, b):
    if not a or not b:
        return len(a) + len(b)
    if a[0] == b[0]:
        return slow_edit(a[1:], b[1:])
    return 1 + min(slow_edit(a[1:], b[1:]), slow_edit(a[1:], b), slow_edit(a, b[1:]))


def slow_lis(values):
    for size in range(len(values), 0, -1):
        if any(all(a < b for a, b in pairwise(run)) for run in combinations(values, size)):
            return size
    return 0


def slow_knapsack(weights, values, capacity):
    return max(
        sum(value for value, take in zip(values, choice, strict=True) if take)
        for choice in product((False, True), repeat=len(weights))
        if sum(weight for weight, take in zip(weights, choice, strict=True) if take) <= capacity
    )


def slow_coins(coins, amount):
    if amount == 0:
        return 0
    return min((1 + slow_coins(coins, amount - c) for c in coins if c <= amount), default=math.inf)


def slow_break(text, words):
    return not text or any(
        text[:end] in words and slow_break(text[end:], words) for end in range(1, len(text) + 1)
    )


def random_text(rng, most, least=0):
    return "".join(rng.choices("abc", k=rng.randint(least, most)))


# ---- small inputs ----


def test_grid_paths_match_brute_force():
    rng = random.Random(61)
    for _ in range(300):
        rows, columns = rng.randint(1, 6), rng.randint(1, 6)
        blocked = [[rng.randrange(4) == 0 for _ in range(columns)] for _ in range(rows)]
        assert grid_paths(blocked) == slow_paths(blocked), blocked
    assert grid_paths([[False]]) == 1
    assert grid_paths([[True]]) == 0


def test_edit_distance_matches_brute_force():
    rng = random.Random(62)
    for _ in range(200):
        a, b = random_text(rng, 5), random_text(rng, 5)
        assert edit_distance(a, b) == slow_edit(a, b), (a, b)
    assert edit_distance("", "") == 0


def test_lis_matches_brute_force():
    rng = random.Random(63)
    for _ in range(200):
        values = [rng.randrange(6) for _ in range(rng.randrange(10))]
        assert longest_increasing_subsequence(values) == slow_lis(values), values
    assert longest_increasing_subsequence([5, 5, 5]) == 1, "strictly increasing"


def test_knapsack_matches_brute_force():
    rng = random.Random(64)
    for _ in range(200):
        size, capacity = rng.randrange(8), rng.randrange(30)
        weights = [rng.randrange(10) for _ in range(size)]
        values = [rng.randrange(20) for _ in range(size)]
        expected = slow_knapsack(weights, values, capacity)
        assert knapsack(weights, values, capacity) == expected, (weights, values, capacity)


def test_min_coins_matches_brute_force_and_beats_greedy():
    rng = random.Random(65)
    for _ in range(200):
        coins, amount = rng.sample(range(2, 9), rng.randint(1, 3)), rng.randrange(20)
        expected = slow_coins(coins, amount)
        assert min_coins(coins, amount) == (-1 if expected == math.inf else expected), (
            coins,
            amount,
        )
    assert min_coins([1, 3, 4], 6) == 2
    assert min_coins([2], 3) == -1
    assert min_coins([7], 0) == 0


def test_word_break_matches_brute_force():
    rng = random.Random(66)
    for _ in range(300):
        words = {random_text(rng, 3, least=1) for _ in range(3)}
        text = random_text(rng, 10)
        assert word_break(text, words) is slow_break(text, words), (text, words)
    assert word_break("", {"a"}) is True
    assert word_break("a", set()) is False


# ---- large inputs ----


def test_a_large_open_grid_needs_a_table():
    size = 1_000
    grid = [[False] * size for _ in range(size)]
    with time_limit(LIMIT):
        assert grid_paths(grid) == math.comb(2 * size - 2, size - 1) % MOD
        grid[700] = [True] * size
        assert grid_paths(grid) == 0
        assert grid_paths([[False] * 2_000] * 2) == 2_000


def test_long_strings_have_an_edit_distance():
    rng = random.Random(67)
    a = "".join(rng.choices("abcd", k=1_500))
    b = "".join("z" if i % 100 == 0 else c for i, c in enumerate(a))  # 15 substitutions
    with time_limit(LIMIT):
        assert edit_distance(a, b) == 15
        assert edit_distance(a, "") == 1_500


def test_lis_of_many_values_is_n_log_n():
    size = 200_000
    zigzag = [i if i % 2 == 0 else i - 2 for i in range(size)]
    with time_limit(LIMIT):
        assert longest_increasing_subsequence(range(size)) == size
        assert size // 2 <= longest_increasing_subsequence(zigzag) <= size // 2 + 1


def test_knapsack_and_coins_with_large_capacities():
    rng = random.Random(68)
    weights = [rng.randrange(1, 300) for _ in range(100)]
    values = [rng.randrange(1, 1_000) for _ in range(100)]
    with time_limit(LIMIT):
        assert 0 < knapsack(weights, values, 10_000) <= sum(values)
        assert knapsack(weights, values, sum(weights)) == sum(values), "everything fits"
        assert min_coins([7, 11, 13, 101, 997, 2_003, 5_003, 10_007], 100_070) == 10


def test_word_break_with_many_overlapping_splits():
    words = {"a" * length for length in range(1, 21)}
    with time_limit(LIMIT):
        assert word_break("a" * 3_000, words) is True
        assert word_break("a" * 3_000 + "b", words) is False
