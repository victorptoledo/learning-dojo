import random

import pytest
from mix import Explained, explain, verdict


def test_one_page_is_really_slower():
    result = explain({"a": (50, 100.0), "b": (50, 100.0)}, {"a": (500, 100.0), "b": (500, 300.0)})
    assert (result.mix, result.real) == pytest.approx((0, 100))
    assert result.groups == {"b": pytest.approx(100)}
    assert verdict(result, 100) == "slower: b (+100.0)"
    assert verdict(result, 101) == "nothing"


def test_both_reasons():
    result = explain({"a": (80, 10.0), "b": (20, 100.0)}, {"a": (50, 12.0), "b": (50, 90.0)})
    assert (result.before, result.after) == pytest.approx((28, 51))
    assert result.real == pytest.approx(-4)
    assert result.mix == pytest.approx(27)
    assert list(result.groups) == ["b", "a"]
    assert verdict(result, 5) == "other requests (+27.0)"


def test_new_and_old_groups_are_mix():
    result = explain({"a": (50, 10.0), "old": (50, 30.0), "x": (0, 7.0)}, {"a": (50, 10.0), "new": (40, 500.0), "x": (10, 9.0), "old": (0, 1.0)})
    assert result.groups == {}
    assert result.real == 0
    assert result.mix == pytest.approx(result.after - result.before)


def test_what_the_dashboard_hides():
    before = {"start": (50, 100.0), "report": (50, 500.0)}
    after = {"start": (75, 180.0), "report": (25, 660.0)}
    result = explain(before, after)
    assert result.after == result.before == 300
    assert verdict(result, 50) == "hidden: start (+60.0)"


def test_faster():
    result = explain({"a": (1, 100.0)}, {"a": (1, 40.0)})
    assert verdict(result, 10) == "faster: a (-60.0)"


def test_verdicts_at_the_border():
    assert verdict(Explained(100, 120, 10, 10, {"a": 10}), 20) == "slower: a (+10.0)"
    assert verdict(Explained(100, 80, -20, 0), 20) == "other requests (-20.0)"
    assert verdict(Explained(100, 100, 20, -20, {"a": -15, "b": -5}), 20) == "hidden: a (-15.0)"
    assert verdict(Explained(100, 100, 0, 0), 1) == "nothing"


def test_equal_pieces_by_name():
    result = explain({"b": (1, 1.0), "a": (1, 9.0), "c": (2, 5.0)}, {"b": (1, 5.0), "a": (1, 5.0), "c": (2, 5.0)})
    assert list(result.groups.items()) == [("a", -1), ("b", 1)]


def test_the_parts_are_the_whole():
    rng = random.Random(11)
    for _ in range(100):
        before, after = ({g: (rng.randint(0, 50), rng.random() * 100) for g in "abcd"} | {"z": (1, 5.0)} for _ in range(2))
        result = explain(before, after)
        assert result.mix + result.real == pytest.approx(result.after - result.before)
        assert sum(result.groups.values()) == pytest.approx(result.real)


def test_no_requests():
    for before, after in [({}, {"a": (1, 1.0)}), ({"a": (1, 1.0)}, {"a": (0, 1.0)})]:
        with pytest.raises(ValueError):
            explain(before, after)
