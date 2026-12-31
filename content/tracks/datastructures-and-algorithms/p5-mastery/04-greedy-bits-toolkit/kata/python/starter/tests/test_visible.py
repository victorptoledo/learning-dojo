from greedy_bits import (
    max_non_overlapping,
    min_arrows,
    min_assignment_cost,
    min_rooms,
    next_same_bit_count,
    remove_k_digits,
    single_number,
)


def test_intervals():
    assert max_non_overlapping([(1, 3), (2, 4), (3, 5)]) == 2
    assert min_rooms([(0, 30), (5, 10), (15, 20)]) == 2
    assert min_arrows([(10, 16), (2, 8), (1, 6), (7, 12)]) == 2


def test_digits():
    assert remove_k_digits("1432219", 3) == "1219"
    assert remove_k_digits("10200", 1) == "200"
    assert remove_k_digits("10", 2) == "0"


def test_bits():
    assert single_number([4, 1, 2, 1, 2]) == 4
    assert next_same_bit_count(6) == 9
    assert min_assignment_cost([[9, 2, 7], [6, 4, 3], [5, 8, 1]]) == 9
