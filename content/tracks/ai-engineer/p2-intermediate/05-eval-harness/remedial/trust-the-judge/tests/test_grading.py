import pytest
from judge import agreement, compare, position_bias

T, F = True, False


def test_places_to_read():
    result = agreement([T, F, T, F, T, F], [T, T, F, F, T, T])
    assert result.too_kind == [1, 5]
    assert result.too_strict == [2]
    assert result.rate == pytest.approx(0.5)


def test_kappa():
    human = [T] * 25 + [F] * 25
    judge = [T] * 20 + [F] * 5 + [T] * 10 + [F] * 15
    result = agreement(human, judge)
    assert result.rate == pytest.approx(0.7)
    assert result.kappa == pytest.approx(0.4)
    assert agreement([T, F], [T, F]).kappa == pytest.approx(1)
    assert agreement([T, F], [F, T]).kappa == pytest.approx(-1)


def test_everybody_always_says_the_same():
    assert agreement([T, T, T], [T, T, T]).kappa == 1.0
    assert agreement([F], [F]).kappa == 1.0
    assert agreement([T, T], [F, F]).kappa == 0


def test_wrong_lists():
    with pytest.raises(ValueError):
        agreement([], [])
    with pytest.raises(ValueError):
        agreement([T, F], [T])


def test_asking_in_both_orders():
    seen = []

    def longer(question, first, second):
        seen.append((question, first, second))
        return "first" if len(first) > len(second) else "second" if len(first) < len(second) else "tie"

    assert compare(longer, "q", "long one", "short") == "a"
    assert seen == [("q", "long one", "short"), ("q", "short", "long one")]
    assert compare(longer, "q", "x", "yy") == "b"
    assert compare(longer, "q", "x", "y") == "tie"


def test_a_judge_who_cannot_decide():
    assert compare(lambda q, first, second: "first", "q", "a", "b") == "tie"
    assert compare(lambda q, first, second: "second", "q", "a", "b") == "tie"
    assert compare(lambda q, first, second: "first" if first == "a" else "tie", "q", "a", "b") == "tie"


def test_the_place_should_not_matter():
    pairs = [("q", "1"), ("q", "2"), ("q", "3"), ("q", "4")]
    verdicts = {"1": "first", "2": "first", "3": "second", "4": "first"}

    def judge(question, first, second):
        assert first == second
        return verdicts[first]

    assert position_bias(judge, pairs) == pytest.approx(0.5)
    assert position_bias(lambda *_: "tie", pairs) == 0
    assert position_bias(lambda *_: "second", pairs) == -1
    assert position_bias(judge, []) == 0
