import json

import pytest
from partial import read


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ('{"a": 1, "b":', {"a": 1}),
        ('{"a": 1, "b": ', {"a": 1}),
        ('{"a": 1, "b"', {"a": 1}),
        ('{"a": 1, "b', {"a": 1}),
        ('{"a": 1,', {"a": 1}),
        ('{"a": 1 ', {"a": 1}),
        ("{", {}),
        ("[", []),
        ("[[[", [[[]]]),
        ('{"a": {"b": [', {"a": {"b": []}}),
        ('{"a": "', {"a": ""}),
    ],
)
def test_what_is_known(text, expected):
    assert read(text) == expected


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ('{"a": 12', {}),
        ('{"a": 12 ', {"a": 12}),
        ("[1, 2", [1]),
        ("[1, 2,", [1, 2]),
        ("[1, -", [1]),
        ("[1.5e", []),
        ("[true, fal", [True]),
        ("[true, null", [True, None]),
        ("[1, 0.", [1]),
    ],
)
def test_numbers_and_words(text, expected):
    assert read(text) == expected


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ('"a\\', "a"),
        ('"a\\u', "a"),
        ('"a\\u00e', "a"),
        ('"a\\u00e9', "aé"),
        ('"a\\ud83d', "a"),
        ('"a\\ud83d\\ude0', "a"),
        ('"a\\ud83d\\ude00', "a😀"),
        ('["{[", "say \\"', ["{[", 'say "']),
        ('"a\\\\', "a\\"),
    ],
)
def test_escapes(text, expected):
    assert read(text) == expected


def test_nothing_known():
    for text in ["", "  \n", "tr", "-", "12"]:
        assert read(text) is None


def test_never_json():
    for text in ['{"a" 1', "[1,,", "}", "[1 2", "{1", '{"a": 1]', "[] x", "[tru,", "[troo", "[01", '"\\x', "[,"]:
        with pytest.raises(ValueError):
            read(text)


def test_every_beginning_of_a_real_answer():
    value = {"title": "Soup \"à la\" 😀", "n": [1, 2.5, -3e2, True, None, {"x": {}}], "e": [], "z": "end"}
    text = json.dumps(value, indent=1)
    assert read(text) == value
    for end in range(len(text)):
        known = read(text[:end])
        assert known is None if end == 0 else isinstance(known, dict)
        assert list(known or {}) == list(value)[: len(known or {})]
        assert value["title"].startswith((known or {}).get("title", ""))
