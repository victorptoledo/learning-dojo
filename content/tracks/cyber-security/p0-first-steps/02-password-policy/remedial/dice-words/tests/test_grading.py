import ast
from pathlib import Path

import pytest

import passphrase
from passphrase import bits, make, words_for, years

DICE = [f"word{i}" for i in range(7_776)]


def test_the_dice_decide():
    seen = []
    picks = iter([2, 0, 1])

    def pick(words):
        seen.append(list(words))
        return words[next(picks)]

    assert make(["a", "b", "a", "c", "b"], 3, pick) == "c a b"
    assert seen == [["a", "b", "c"]] * 3


def test_real_dice():
    phrases = {make(DICE, 6) for _ in range(200)}
    assert len(phrases) == 200
    assert all(len(phrase.split()) == 6 and set(phrase.split()) <= set(DICE) for phrase in phrases)


def test_the_strength():
    assert bits(DICE, 4) == pytest.approx(51.7, abs=0.01)
    assert bits(DICE, 6) == pytest.approx(77.55, abs=0.01)
    assert bits(["a", "b", "a", "b"], 5) == 5


def test_how_many_words():
    assert words_for(DICE, 77) == 6
    assert words_for(DICE, 78) == 7
    assert words_for(["a", "b"], 8) == 8
    assert words_for(DICE, 1) == 1


def test_the_time_of_an_attacker():
    assert years(bits(DICE, 4), 10**10) * 365 == pytest.approx(2.1, abs=0.05)
    assert years(bits(DICE, 6), 10**10) > 100_000
    assert years(1, 1) == pytest.approx(1 / (365 * 86_400))


def test_lists_without_a_choice():
    for words in ([], ["a"], ["a", "a"]):
        for function in (make, bits, words_for):
            with pytest.raises(ValueError):
                function(words, 1)
    for function in (make, bits):
        with pytest.raises(ValueError):
            function(DICE, 0)


def test_no_random_module():
    assert make(DICE, 1) in DICE
    tree = ast.parse(Path(passphrase.__file__).read_text())
    names = {alias.name for node in ast.walk(tree) if isinstance(node, ast.Import) for alias in node.names}
    names |= {node.module for node in ast.walk(tree) if isinstance(node, ast.ImportFrom)}
    assert "random" not in names, "the numbers of random can be predicted"
