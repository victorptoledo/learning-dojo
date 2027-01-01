import random

import pytest
from text_search import (
    count_all,
    find_all,
    longest_repeated,
    prefix_function,
    smallest_period,
)
from time_limit import time_limit

LIMIT = 6


def letters(rng, length, alphabet):
    return "".join(rng.choices(alphabet, k=length))


# ---- slow references ----


def slow_prefix_function(p):
    prefixes = [p[: i + 1] for i in range(len(p))]
    return [max(k for k in range(len(s)) if s[:k] == s[len(s) - k :]) for s in prefixes]


def slow_find(text, pattern):
    return [i for i in range(len(text)) if text[i : i + len(pattern)] == pattern]


def slow_period(s):
    return next((p for p in range(1, len(s) + 1) if s[:p] * (len(s) // p) == s), 0)


def slow_repeated(s):
    for length in range(len(s) - 1, 0, -1):
        for i in range(len(s) - length + 1):
            if s.find(s[i : i + length], i + 1) >= 0:
                return s[i : i + length]
    return ""


def test_every_function_matches_a_slow_reference():
    rng = random.Random(1)
    for _ in range(600):
        alphabet = "abc"[: rng.randint(1, 3)]
        text = letters(rng, rng.randrange(30), alphabet)
        pattern = letters(rng, rng.randint(1, 5), alphabet)
        assert prefix_function(pattern) == slow_prefix_function(pattern), pattern
        assert find_all(text, pattern) == slow_find(text, pattern), (text, pattern)
        assert smallest_period(text) == slow_period(text), text
        assert longest_repeated(text) == slow_repeated(text), text
        length = rng.randint(1, 4)
        patterns = [letters(rng, length, alphabet) for _ in range(rng.randint(1, 5))]
        expected = {p: len(slow_find(text, p)) for p in patterns}
        assert count_all(text, patterns) == expected, (text, patterns)


def test_periods_and_edges():
    assert smallest_period("") == 0
    assert smallest_period("q") == 1
    assert smallest_period("abaab") == 5  # its border does not divide the length
    assert smallest_period("abaabaaba") == 3
    assert prefix_function("") == []
    assert find_all("", "a") == []
    assert find_all("ab", "abc") == []
    assert longest_repeated("") == ""
    assert longest_repeated("x") == ""
    assert longest_repeated("aaaa") == "aaa"
    assert longest_repeated("abxyab") == "ab"
    assert longest_repeated("abcdcdab") == "ab"  # among the longest, the one that occurs first
    assert longest_repeated("😀x😀") == "😀"
    assert find_all("é😀é😀", "😀") == [1, 3]
    assert count_all("abc", []) == {}
    assert count_all("abc", ["abcd"]) == {"abcd": 0}
    assert count_all("aaaa", ["aa", "aa"]) == {"aa": 3}  # a repeated pattern counts once
    assert count_all("aaaa", iter(["aa"])) == {"aa": 3}


def test_bad_input_is_refused():
    with pytest.raises(ValueError):
        find_all("abc", "")
    for patterns in (["ab", "abc"], [""], ["a", ""]):
        with pytest.raises(ValueError):
            count_all("abc", patterns)


# ---- scale ----


def test_repetitive_text_and_pattern():
    text = "a" * 1_500_000
    with time_limit(LIMIT):
        assert find_all(text, "a" * 500_000) == list(range(1_000_001))
        assert find_all(text, "a" * 500_000 + "b") == []
    with time_limit(LIMIT):
        assert smallest_period(text) == 1
        assert smallest_period(text + "b") == 1_500_001


def test_many_patterns_of_one_length():
    rng = random.Random(2)
    text = letters(rng, 400_000, "ab")
    starts = [rng.randrange(len(text) - 300) for _ in range(10_000)]
    present = [text[i : i + 300] for i in starts]
    absent = [letters(rng, 300, "ab") for _ in range(10_000)]
    with time_limit(LIMIT):
        counts = count_all(text, present + absent)
    assert counts == dict.fromkeys(present, 1) | dict.fromkeys(absent, 0)


def test_very_long_patterns():
    rng = random.Random(4)
    text = letters(rng, 400_000, "ab")
    patterns = [text[i : i + 100_000] for i in rng.sample(range(300_000), 10)]
    with time_limit(LIMIT):
        assert count_all(text, patterns) == dict.fromkeys(patterns, 1)


def test_longest_repeat_in_a_long_text():
    rng = random.Random(3)
    a, b, c, planted = (letters(rng, n, "abcdefghijklm") for n in (40_000, 40_000, 20_000, 500))
    twice = letters(rng, 50_000, "abcd")
    with time_limit(LIMIT):
        assert longest_repeated(f"{a}<{planted}>{b}[{planted}]{c}") == planted
        assert longest_repeated(twice + twice) == twice
