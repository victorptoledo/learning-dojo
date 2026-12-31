import pytest
from chat import mask, parse_size, plain


@pytest.mark.parametrize(
    ("name", "key"),
    [
        ("  JOSÉ ", "jose"),
        ("Jose\u0301", "jose"),
        ("\uff4a\uff4f\uff53\uff45", "jose"),
        ("Weiß", "weiss"),
        ("São Tomé", "sao tome"),
    ],
)
def test_plain_keys(name, key):
    assert plain(name) == key


def test_mask_ignores_case_and_keeps_the_length():
    assert mask("Darn, that darned C++ again", ["darn", "c++"]) == "****, that darned *** again"


def test_mask_only_whole_words():
    text = "cats concat cat_ cafés"
    assert mask(text, ["cat", "café"]) == text


def test_mask_treats_words_as_literal_text():
    assert mask("axb a.b", ["a.b"]) == "axb ***"


def test_mask_prefers_the_longest_word():
    assert mask("c c++", ["c", "c++"]) == "* ***"
    assert mask("new york is new", ["new", "new york"]) == "******** is ***"


def test_mask_without_words():
    assert mask("hello", []) == "hello"
    assert mask("hello", [""]) == "hello"


@pytest.mark.parametrize(
    ("text", "size"),
    [("512 B", 512), ("10KB", 10_240), (" 3 mb ", 3_145_728), ("0 Kb", 0)],
)
def test_sizes(text, size):
    assert parse_size(text) == size


@pytest.mark.parametrize(
    "text",
    ["", "10", "KB", "1.5 MB", "-1 KB", "10 KB extra", "\u0663 KB", "10 GB", "1 0 KB", "10 \u212aB"],
)
def test_not_a_size(text):
    with pytest.raises(ValueError):
        parse_size(text)
