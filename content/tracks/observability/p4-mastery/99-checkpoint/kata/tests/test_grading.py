import copy

import pytest
from investigate import budget_spent, culprit, investigate, onset, self_times, suspects


def points(first, *bad_per_thousand):
    """One point per minute, given the failures per thousand requests; None is no traffic."""
    out = []
    for minute, bad in enumerate(bad_per_thousand, first):
        total = 0 if bad is None else 1000
        out.append({"minute": minute, "good": total - (bad or 0), "total": total})
    return out


def span(id, parent, start, end, service="shop", name="work"):
    fields = {"id": id, "parent": parent, "start": start, "end": end}
    return {**fields, "service": service, "name": name}


def approx(times):
    return {key: pytest.approx(value) for key, value in times.items()}


def test_onset_is_the_first_minute_of_a_long_enough_run():
    assert onset(points(600, 0, 20, 20, 1, 20, 30, 40, 0), 0.999) == 604


def test_onset_needs_a_burn_rate_above_the_factor():
    assert onset(points(0, 14, 14, 14), 0.999) is None
    assert onset(points(0, 15, 15, 15), 0.999) == 0
    assert onset(points(0, 15, 15, 15), 0.99) is None
    assert onset(points(0, 3, 3), 0.999, factor=2, need=2) == 0


def test_a_minute_without_traffic_neither_counts_nor_ends_the_run():
    assert onset(points(0, 0, 50, None, 50, None, 50), 0.999) == 1
    assert onset(points(0, 50, None, None, 50), 0.999) is None


def test_budget_spent():
    assert budget_spent(points(0, 100, 300, None), 0.999, 1_000_000) == pytest.approx(0.4)


def test_self_time_subtracts_the_children():
    trace = [
        span("a", None, 0, 10, name="root"),
        span("b", "a", 1, 4, name="db"),
        span("c", "a", 5, 9, name="bank"),
        span("d", "c", 5, 8, name="tls"),
    ]
    expected = {("shop", "root"): 3, ("shop", "db"): 3, ("shop", "bank"): 1, ("shop", "tls"): 3}
    assert self_times(trace) == approx(expected)


def test_overlapping_children_are_covered_once():
    trace = [
        span("a", None, 0, 10, name="root"),
        span("b", "a", 1, 8, name="x"),
        span("c", "a", 2, 3, name="x"),
        span("d", "a", 6, 9, name="x"),
    ]
    assert self_times(trace) == approx({("shop", "root"): 2, ("shop", "x"): 11})


def test_children_outside_the_parent_only_count_inside_it():
    trace = [
        span("a", None, 10, 20, name="root"),
        span("b", "a", 8, 12, name="early"),
        span("c", "a", 19, 25, name="late"),
        span("d", "a", 30, 31, name="after"),
    ]
    assert self_times(trace)[("shop", "root")] == pytest.approx(7)


def test_an_orphan_is_a_root():
    assert self_times([span("b", "lost", 0, 2)]) == approx({("shop", "work"): 2})


def test_culprit_looks_at_own_time_and_not_at_the_whole_span():
    good = [[span("a", None, 0, 1, "gate", "in"), span("b", "a", 0.2, 0.8, "bank", "pay")]]
    bad = [[span("a", None, 0, 6, "gate", "in"), span("b", "a", 0.2, 5.8, "bank", "pay")]]
    service, name, extra = culprit(bad, good)
    assert (service, name) == ("bank", "pay")
    assert extra == pytest.approx(5)


def test_culprit_uses_the_mean_over_all_traces():
    quick = [span("a", None, 0, 1, name="always")]
    rare = [span("a", None, 0, 1.4, name="always"), span("r", None, 0, 1, name="rare")]
    plain = [span("a", None, 0, 1.4, name="always")]
    found = culprit([rare, plain, plain, plain], [quick])
    assert found[1] == "always"
    assert found[2] == pytest.approx(0.4)


def test_culprit_without_an_answer():
    trace = [span("a", None, 0, 1)]
    assert culprit([], [trace]) is None
    assert culprit([trace], []) is None
    assert culprit([trace], [trace]) is None


def test_culprit_tie_is_alphabetical():
    trace = [span("b", None, 0, 1, name="b"), span("a", None, 0, 1, name="a")]
    assert culprit([trace], [[]]) == ("shop", "a", 1)


def test_suspects_are_before_the_start_and_closest_first():
    changes = [
        {"minute": minute, "what": what}
        for minute, what in [(570, "old"), (571, "edge"), (600, "x"), (601, "now"), (600, "y"), (602, "after")]
    ]
    assert [c["what"] for c in suspects(changes, 601)] == ["now", "x", "y", "edge"]
    assert [c["what"] for c in suspects(changes, 601, window=0)] == ["now"]


@pytest.fixture
def evidence():
    good = [span("a", None, 0, 0.3, "shop", "POST /pay"), span("b", "a", 0.1, 0.3, "acme", "POST /charge")]
    bad = [span("a", None, 0, 5.1, "shop", "POST /pay"), span("b", "a", 0.1, 5.1, "acme", "POST /charge")]
    return {
        "points": points(600, 5, 0, 200, 100, 80, 1, 20, 0),
        "bad": [bad, bad],
        "good": [good, good, good],
        "changes": [
            {"minute": 595, "what": "deploy shop 41"},
            {"minute": 601, "what": "enable retries"},
            {"minute": 610, "what": "rollback"},
        ],
        "month_total": 1_000_000,
    }


def test_the_whole_report(evidence):
    before = copy.deepcopy(evidence)
    report = investigate(evidence, 0.999)
    assert evidence == before
    assert (report["start"], report["minutes"]) == (602, 4)
    assert report["budget_spent"] == pytest.approx(0.401)
    assert report["culprit"][:2] == ("acme", "POST /charge")
    assert report["suspects"] == ["enable retries", "deploy shop 41"]
    assert report["summary"] == (
        "Started at 10:02 and lasted 4 bad minutes.\n"
        "It spent 40% of the month's error budget.\n"
        "Slowest part: acme POST /charge, +4.80 s per request.\n"
        "Changed just before: enable retries; deploy shop 41."
    )


def test_a_report_without_culprit_or_suspects(evidence):
    evidence.update(bad=[], changes=[])
    report = investigate(evidence, 0.999)
    assert report["culprit"] is None
    assert report["suspects"] == []
    assert len(report["summary"].splitlines()) == 2


def test_no_incident_no_report(evidence):
    evidence["points"] = points(600, 1, 0, 90, 2)
    assert investigate(evidence, 0.999) is None
