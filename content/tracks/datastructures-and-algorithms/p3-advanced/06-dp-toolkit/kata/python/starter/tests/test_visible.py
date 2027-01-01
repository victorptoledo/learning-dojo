from dp import (
    edit_distance,
    grid_paths,
    knapsack,
    longest_increasing_subsequence,
    min_coins,
    word_break,
)


def test_the_examples_of_the_readme():
    assert grid_paths([[False] * 3] * 3) == 6
    assert edit_distance("kitten", "sitting") == 3
    assert longest_increasing_subsequence([10, 9, 2, 5, 3, 7, 101, 18]) == 4
    assert knapsack([1, 3, 4, 5], [1, 4, 5, 7], 7) == 9
    assert min_coins([1, 3, 4], 6) == 2
    assert word_break("applepenapple", {"apple", "pen"})
