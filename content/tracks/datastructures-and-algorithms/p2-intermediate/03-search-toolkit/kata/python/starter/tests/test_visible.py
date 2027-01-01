from search import (
    combination_sum,
    count_inversions,
    kth_smallest,
    lower_bound,
    min_ship_capacity,
    search_rotated,
)


def test_the_examples_of_the_readme():
    assert lower_bound([1, 3, 3, 3, 8], 3) == 1
    assert search_rotated([30, 40, 50, 10, 20], 10) == 3
    assert min_ship_capacity([3, 2, 2, 4, 1, 4], 3) == 6
    assert kth_smallest([5, 1, 3, 2, 4], 3) == 3
    assert count_inversions([2, 4, 1, 3, 5]) == 3
    assert combination_sum([2, 3, 5], 8) == [[2, 2, 2, 2], [2, 3, 3], [3, 5]]
