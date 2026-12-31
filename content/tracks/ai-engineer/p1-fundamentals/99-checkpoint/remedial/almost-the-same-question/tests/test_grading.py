import math

import pytest
from cache import Answer, SemanticCache


def test_the_threshold_is_included():
    vectors = {"a": [1.0, 0.0], "b": [0.5, math.sqrt(0.75)], "c": [0.49, math.sqrt(1 - 0.49**2)]}
    cache = SemanticCache(vectors.__getitem__, str.upper, threshold=0.5)
    assert cache.answer("a") == Answer("A", False, None)
    assert cache.answer("b") == Answer("A", True, 0.5)
    vectors["b"] = [0.0, -1.0]
    assert cache.answer("c") == Answer("C", False, None)
    assert (cache.hits, cache.misses) == (1, 2)


def test_the_most_similar_wins_and_then_the_newest():
    vectors = {"far": [0.6, 0.8], "near": [1.0, 0.0], "q": [0.96, 0.28], "other": [0.0, 1.0]}
    cache = SemanticCache(vectors.__getitem__, str.upper, threshold=0.7)
    cache.answer("near")
    cache.answer("other")
    cache.answer("far")
    assert cache.answer("q") == Answer("NEAR", True, 0.96)


def test_two_equal_ones_the_newest_wins():
    vectors = {"old": [0.8, 0.6], "new": [0.8, -0.6], "q": [1.0, 0.0]}
    cache = SemanticCache(vectors.__getitem__, str.upper, threshold=0.7)
    cache.answer("old")
    cache.answer("new")
    assert cache.answer("q") == Answer("NEW", True, 0.8)


def test_numbers_must_be_the_same():
    asked = []
    cache = SemanticCache(lambda text: [1.0], lambda text: asked.append(text) or text)
    assert not cache.answer("refund for order 17").cached
    assert not cache.answer("refund for order 71").cached
    assert not cache.answer("refund").cached
    assert not cache.answer("refund for order 17 or 71").cached
    assert cache.answer("17: a refund?").text == "refund for order 17"
    assert cache.answer("71 and then 17").text == "refund for order 17 or 71"
    assert not cache.answer("order 1 7").cached
    assert len(asked) == 5


def test_nobody_sees_the_answer_of_somebody_else():
    answers = iter("abcdef")
    cache = SemanticCache(lambda text: [1.0], lambda text: next(answers))
    assert cache.answer("my address?", "ada").text == "a"
    assert cache.answer("my address?", "bob").text == "b"
    assert cache.answer("my address?").text == "c"
    assert cache.answer("my address?", "ada").text == "a"
    cache.forget("ada")
    cache.forget("nobody")
    assert cache.answer("my address?", "ada").text == "d"
    assert cache.answer("my address?", "bob").text == "b"


def test_old_answers():
    time = [0.0]
    answers = iter("abcdef")
    cache = SemanticCache(lambda text: [1.0], lambda text: next(answers), seconds=60, now=lambda: time[0])
    assert cache.answer("q").text == "a"
    time[0] = 59.9
    assert cache.answer("q").text == "a"
    time[0] = 60
    assert cache.answer("q").text == "b", "a hit does not make it younger"
    time[0] = 119
    assert cache.answer("q").text == "b"


def test_an_error_is_no_answer():
    calls = []

    def ask(text):
        calls.append(text)
        if len(calls) == 1:
            raise ConnectionError("offline")
        return "fine"

    cache = SemanticCache(lambda text: [1.0], ask)
    with pytest.raises(ConnectionError):
        cache.answer("q")
    assert cache.answer("q") == Answer("fine", False)
    assert cache.answer("q").cached
