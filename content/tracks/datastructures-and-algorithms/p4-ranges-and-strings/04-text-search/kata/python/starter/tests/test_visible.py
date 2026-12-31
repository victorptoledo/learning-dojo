from text_search import (
    count_all,
    find_all,
    longest_repeated,
    prefix_function,
    smallest_period,
)


def test_prefix_function_and_overlapping_matches():
    assert prefix_function("ababaca") == [0, 0, 1, 2, 3, 0, 1]
    assert find_all("aaaa", "aa") == [0, 1, 2]
    assert find_all("xyababab", "abab") == [2, 4]


def test_periods():
    assert smallest_period("abcabcabc") == 3
    assert smallest_period("abcab") == 5
    assert smallest_period("zzzz") == 1


def test_many_patterns_and_repeats():
    assert count_all("banana", ["ana", "nan", "xyz"]) == {"ana": 2, "nan": 1, "xyz": 0}
    assert longest_repeated("banana") == "ana"
    assert longest_repeated("abc") == ""
