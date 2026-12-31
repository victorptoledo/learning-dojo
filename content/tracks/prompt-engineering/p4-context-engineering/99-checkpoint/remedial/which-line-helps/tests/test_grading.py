import pytest
from ablation import effects, shorten


class Points:
    """The score is the sum of the points of the different lines. It remembers its calls."""

    def __init__(self, points, start=0.0):
        self.points = points
        self.start = start
        self.seen = []

    def __call__(self, lines):
        self.seen.append(tuple(lines))
        return self.start + sum(self.points.get(line, 0) for line in set(lines))


def test_helpful_and_harmful_lines():
    score = Points({"a": 0.1, "b": 0.3, "c": -0.2, "d": 0.1}, start=0.2)
    found = effects(["a", "b", "c", "d"], score)
    assert [effect.line for effect in found] == ["b", "a", "d", "c"]
    assert [effect.effect for effect in found] == pytest.approx([0.3, 0.1, 0.1, -0.2])
    assert len(score.seen) == 5
    assert effects([], score) == []


def test_the_harmful_one_goes_first_and_then_the_longest():
    score = Points({"bad": -0.2, "good": 0.5})
    result = shorten(["x", "bad", "long", "good", "size"], score)
    assert result.lines == ["good"]
    assert result.removed == ["bad", "long", "size", "x"]
    assert (result.before, result.after) == pytest.approx((0.3, 0.5))


def test_small_losses_do_not_add_up():
    lines = ["a", "b", "c", "d"]
    points = dict.fromkeys(lines, 0.04)
    assert shorten(lines, Points(points)).lines == lines
    result = shorten(lines, Points(points), tolerance=0.1)
    assert result.removed == ["a", "b"]
    assert result.after == pytest.approx(0.08)
    assert shorten(lines, Points(points), tolerance=0.08).removed == ["a", "b"]


def test_better_than_before_makes_room():
    score = Points({"bad": -0.3, "a": 0.1, "b": 0.1, "c": 0.4})
    result = shorten(["a", "b", "bad", "c"], score)
    assert result.lines == ["c"]
    assert result.after >= result.before - 1e-9


def test_lines_that_must_stay():
    result = shorten(["never give medical advice", "x", "y"], Points({}), keep=["never give medical advice"])
    assert result.lines == ["never give medical advice"]
    assert shorten(["a"], Points({}), keep={"a"}).calls == 1


def test_two_lines_that_need_only_one_of_them():
    def score(lines):
        return float("Use JSON." in lines or "Reply as JSON." in lines)

    result = shorten(["Use JSON.", "Reply as JSON."], score)
    assert result.lines == ["Use JSON."]


def test_never_the_same_prompt_twice():
    score = Points({"a": 1})
    result = shorten(["x", "a", "x", "x"], score)
    assert result.removed == ["x", "x", "x"]
    assert len(score.seen) == len(set(score.seen)) == result.calls


def test_the_old_prompt_stays():
    lines = ["a", "b"]

    def score(given):
        given.clear()
        return 0.5

    assert shorten(lines, score).lines == []
    effects(lines, score)
    assert lines == ["a", "b"]


def test_almost_equal_numbers():
    values = {("a", "bb"): 0.3, ("a",): 0.1 + 0.2 - 1e-12, ("bb",): 0.3, (): 0.0}
    result = shorten(["a", "bb"], lambda lines: values[tuple(lines)])
    assert result.removed == ["bb"]
