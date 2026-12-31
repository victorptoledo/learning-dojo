from math import log

import pytest
from hesitation import Token, margin, perplexity, probability, weak_spots


def token(text, own, **others):
    return Token(text, log(own), {name: log(p) for name, p in others.items()})


def test_the_whole_text():
    tokens = [token("a", 0.5), token("b", 0.5), token("c", 0.2)]
    assert probability(tokens) == pytest.approx(0.05)
    assert probability([]) == 1.0
    assert probability([token("x", 0.5)] * 5000) == 0.0


def test_perplexity():
    assert perplexity([token("x", 0.25)] * 7) == pytest.approx(4)
    assert perplexity([token("x", 1)] * 3) == pytest.approx(1)
    assert perplexity([token("x", 0.5), token("x", 0.125)]) == pytest.approx(4)
    assert perplexity([token("x", 0.25)] * 5000) == pytest.approx(4)
    assert perplexity([]) == 1.0


def test_the_margin():
    assert margin(token("x", 0.6, y=0.1, z=0.3)) == pytest.approx(0.3)
    assert margin(token("x", 0.2, y=0.7)) == pytest.approx(-0.5)
    assert margin(token("x", 0.1)) == 1.0


def test_two_spots():
    tokens = [token("The ", 0.9, A=0.1), token("cat", 0.3, dog=0.25), token(" is ", 0.9), token("red", 0.5, blue=0.4)]
    spots = weak_spots(tokens)
    assert [(s.start, s.end, s.text, s.instead) for s in spots] == [(4, 7, "cat", "dog"), (11, 14, "red", "blue")]
    assert spots[1].margin == pytest.approx(0.1)


def test_side_by_side():
    tokens = [token("19", 0.4, x=0.3), token("84", 0.3, y=0.5), token("-", 0.4, z=0.35), token("ok", 1)]
    [spot] = weak_spots(tokens)
    assert (spot.start, spot.end, spot.text, spot.instead) == (0, 5, "1984-", "y")
    assert spot.margin == pytest.approx(-0.2)


def test_spaces_are_never_weak():
    tokens = [token("a", 0.4, b=0.3), token(" \n", 0.4, c=0.4), token("d", 0.4, e=0.3)]
    assert [(s.start, s.text) for s in weak_spots(tokens)] == [(0, "a"), (3, "d")]


def test_another_limit():
    tokens = [token("a", 0.7, b=0.2)]
    assert weak_spots(tokens) == []
    assert len(weak_spots(tokens, below=0.6)) == 1
    assert weak_spots([]) == []
