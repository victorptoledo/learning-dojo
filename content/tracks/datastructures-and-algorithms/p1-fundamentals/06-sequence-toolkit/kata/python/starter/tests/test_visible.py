from sequences import (
    balanced,
    count_subarrays_with_sum,
    longest_unique_run,
    next_greater,
    pair_with_sum,
    shortest_window_with_sum,
)


def test_the_examples_of_the_readme():
    assert pair_with_sum([1, 2, 4, 4, 7, 11], 8) == (0, 4)
    assert longest_unique_run("abcabcbb") == 3
    assert next_greater([2, 1, 2, 4, 3]) == [4, 2, 4, -1, -1]
    assert balanced("f(a[i]) { return; }")
    assert not balanced("([)]")
    assert count_subarrays_with_sum([1, 1, 1], 2) == 2
    assert shortest_window_with_sum([2, 3, 1, 2, 4, 3], 7) == 2
