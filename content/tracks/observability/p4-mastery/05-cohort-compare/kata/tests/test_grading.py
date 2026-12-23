import copy

import pytest
from compare import compare, explain, label


def failed(event):
    return event["status"] >= 500


def group(count, status, **fields):
    return [{"status": status, **fields} for _ in range(count)]


OPTIONS = {"ignore": ("status",)}


@pytest.mark.parametrize(
    ("value", "expected"),
    [(0, "<10"), (10, "10-50"), (49.9, "10-50"), (50, ">=50"), (1000, ">=50"), (None, None)],
)
def test_label_with_bounds(value, expected):
    assert label(value, [10, 50]) == expected


def test_label_without_bounds_is_the_value():
    assert label("acme", None) == "acme"
    assert label(7, None) == 7


def test_label_with_a_single_bound():
    assert [label(n, [2.5]) for n in (1, 2.5)] == ["<2.5", ">=2.5"]


def test_shares_are_compared_and_not_counts():
    events = (
        group(9, 500, os="android", provider="acme")
        + group(1, 500, os="ios", provider="acme")
        + group(180, 200, os="android", provider="zeta")
        + group(20, 200, os="ios", provider="acme")
    )
    findings = compare(events, failed, **OPTIONS)
    assert [(f.key, f.value) for f in findings] == [("provider", "acme")]
    best = findings[0]
    assert (best.bad_share, best.good_share, best.bad_count) == (1, 0.1, 10)
    assert best.difference == pytest.approx(0.9)


def test_a_missing_field_can_be_the_answer():
    events = group(10, 500, route="/pay") + group(90, 200, route="/pay", coupon="X")
    assert [(f.key, f.value) for f in compare(events, failed, **OPTIONS)] == [("coupon", None)]


def test_small_groups_are_left_out():
    events = group(4, 500, beta=True) + group(16, 500, beta=False) + group(80, 200, beta=False)
    assert compare(events, failed, **OPTIONS) == []
    assert [f.value for f in compare(events, failed, min_bad=4, **OPTIONS)] == [True]


def test_identifiers_are_left_out():
    events = [{**e, "id": n, "pair": n // 2} for n, e in enumerate(group(10, 500) + group(10, 200))]
    keys = {f.key for f in compare(events, failed, min_bad=1, **OPTIONS)}
    assert keys == {"pair"}


def test_numbers_are_compared_in_buckets():
    sizes = [{"status": 500, "mb": 60 + n} for n in range(10)]
    sizes += [{"status": 200, "mb": n} for n in range(40)]
    findings = compare(sizes, failed, bounds={"mb": [10, 50]}, **OPTIONS)
    assert [(f.value, f.bad_share, f.good_share) for f in findings] == [(">=50", 1, 0)]


def test_ties_are_ordered_by_name_and_value():
    events = group(5, 500, b=1, a="y") + group(5, 500, b=1, a="x") + group(10, 200, b=2, a="z")
    order = [(f.key, f.value) for f in compare(events, failed, **OPTIONS)]
    assert order == [("b", 1), ("a", "x"), ("a", "y")]


def test_without_two_groups_there_is_nothing_to_compare():
    assert compare([], failed) == []
    assert compare(group(9, 500, a=1), failed) == []
    assert compare(group(9, 200, a=1), failed) == []


def test_the_events_are_not_changed():
    events = group(10, 500, a=1) + group(10, 200, a=2)
    before = copy.deepcopy(events)
    explain(events, failed, **OPTIONS)
    assert events == before


def test_a_companion_disappears_once_the_cause_is_removed():
    # Version 41 runs mostly with acme, and only acme fails.
    events = (
        group(40, 500, provider="acme", version=41)
        + group(5, 200, provider="acme", version=41)
        + group(10, 200, provider="zeta", version=41)
        + group(100, 200, provider="zeta", version=40)
    )
    first = compare(events, failed, **OPTIONS)
    assert [f.key for f in first] == ["provider", "version"]
    assert [(f.key, f.value) for f in explain(events, failed, **OPTIONS)] == [("provider", "acme")]


def test_two_separate_causes_are_both_found():
    events = (
        group(30, 500, provider="acme", region="eu", mb=1)
        + group(12, 500, provider="zeta", region="br", mb=90)
        + group(100, 200, provider="zeta", region="eu", mb=1)
        + group(100, 200, provider="zeta", region="br", mb=1)
    )
    causes = explain(events, failed, bounds={"mb": [50]}, **OPTIONS)
    assert [(f.key, f.value) for f in causes] == [("provider", "acme"), ("mb", ">=50")]
    assert causes[1].bad_share == 1


def test_noise_explains_nothing():
    events = group(55, 500, coin="heads") + group(45, 500, coin="tails")
    events += group(500, 200, coin="heads") + group(500, 200, coin="tails")
    assert explain(events, failed, **OPTIONS) == []
