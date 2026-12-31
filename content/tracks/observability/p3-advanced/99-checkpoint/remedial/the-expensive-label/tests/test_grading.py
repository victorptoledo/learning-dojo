import copy

import pytest
from bill import Label, Saving, bill, by_metric, labels, plan


def one(name, **more):
    return {"__name__": name, **more}


PODS = [one("cpu", pod=f"p{i}", version=f"v{i}", zone="ab"[i % 2]) for i in range(10)]
SERIES = [*PODS, one("up"), one("up"), one("old", x="1"), one("old", x="2"), one("mem", pod="1"), one("mem", pod="2", node="n")]


def test_the_largest_first():
    assert by_metric(SERIES) == [("cpu", 10), ("mem", 2), ("old", 2), ("up", 1)]
    assert by_metric([]) == []


def test_labels_that_go_together():
    assert labels(SERIES, "cpu") == [Label("pod", 10, 10), Label("version", 10, 10), Label("zone", 2, 10)]
    both = plan(PODS, {"cpu": {"zone"}})
    assert both == [Saving("cpu", ("pod", "version"), 8)]


def test_a_label_that_some_have():
    assert labels(SERIES, "mem") == [Label("node", 1, 2), Label("pod", 2, 2)]
    series = [one("m", a="1"), one("m", a="1", b="x"), one("m", a="1", b="y")]
    assert labels(series, "m") == [Label("b", 2, 1), Label("a", 1, 3)]


def test_no_labels():
    assert labels(SERIES, "up") == []
    assert labels(SERIES, "nothing") == []


def test_values_do_not_mix():
    series = [one("m", a="b", c="d"), one("m", a="d", c="b"), one("m", a="b", c="d")]
    assert by_metric(series) == [("m", 2)]


def test_the_plan():
    used = {"cpu": {"zone", "pod"}, "mem": set(), "up": {"job"}, "gone": {"x"}}
    assert plan(SERIES, used) == [Saving("old", (), 2), Saving("mem", ("node", "pod"), 1)]
    everything = plan(SERIES, {})
    assert [(s.metric, s.saved) for s in everything] == [("cpu", 10), ("mem", 2), ("old", 2), ("up", 1)]


def test_the_bill():
    before = copy.deepcopy(SERIES)
    assert bill(SERIES, {"cpu": {"zone"}, "up": set()}, price=200) == pytest.approx((3.0, 0.6))
    assert bill([], {}, 200) == (0, 0)
    assert SERIES == before


def test_many():
    series = [one("m", user=str(i), code=str(i % 5)) for i in range(50_000)]
    assert labels(series, "m") == [Label("user", 50_000, 5), Label("code", 5, 50_000)]
