import random
from itertools import pairwise

import pytest
from order import Example, fair_order, problems


def labels(text):
    """'aab' are three examples with the labels a, a and b."""
    return [Example(f"text {i}", label) for i, label in enumerate(text)]


def order(text):
    return "".join(example.output for example in fair_order(labels(text)))


def test_one_input_with_two_labels():
    examples = [Example("Free  money", "spam"), Example("Hello", "ham"), Example("hello", "ham"), Example(" free money", "ham"), Example("HELLO", "x")]
    assert problems(examples) == ["'Free  money' is both ham and spam", "'Hello' is both ham and x", "ham has 3 of 5 examples"]


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("", []),
        ("aaaaaa", []),
        ("aab", []),
        ("aabb", []),
        ("aaba", ["a has 3 of 4 examples"]),
        ("abab", []),
        ("babaaaa", ["a has 5 of 7 examples", "the last 4 examples are a"]),
        ("bbcaaa", ["the last 3 examples are a"]),
        ("baa", []),
    ],
)
def test_too_many_and_too_late(text, expected):
    assert problems(labels(text)) == expected


@pytest.mark.parametrize(
    ("text", "expected"),
    [("", ""), ("aaa", "aaa"), ("aaabbb", "ababab"), ("abc", "abc"), ("bbaacc", "bacbac"), ("aaaaab", "abaaaa"), ("aabbbc", "babcab"), ("cbaaa", "acaba")],
)
def test_taking_turns(text, expected):
    assert order(text) == expected


def test_the_same_examples():
    examples = labels("abbab")
    before = list(examples)
    ordered = fair_order(examples)
    assert examples == before
    assert sorted(ordered, key=lambda e: e.input) == before
    assert [e.input for e in ordered if e.output == "b"] == ["text 1", "text 2", "text 4"]


def test_no_neighbours_when_it_is_possible():
    rng = random.Random(2)
    for _ in range(200):
        text = "".join(rng.choice("abcd") for _ in range(rng.randint(1, 12)))
        ordered = order(text)
        assert sorted(ordered) == sorted(text)
        if max(map(text.count, "abcd")) <= (len(text) + 1) // 2:
            assert all(a != b for a, b in pairwise(ordered)), (text, ordered)
