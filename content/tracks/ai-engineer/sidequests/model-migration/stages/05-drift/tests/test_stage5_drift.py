"""Stage 5 contract: notice when production traffic stops looking like what you evaluated on."""

import pytest

from migration import DriftMonitor, histogram, level, psi


def test_histogram_bins():
    assert histogram([0, 49, 50, 199, 200, 5000], [0, 50, 200, 1000]) == [2, 2, 1, 1]
    assert histogram([], [0, 10]) == [0, 0]


def test_psi():
    assert psi([50, 30, 20], [50, 30, 20]) == 0.0
    assert psi([50, 30, 20], [40, 35, 25]) == 0.0412
    assert psi([50, 30, 20], [10, 30, 60]) == 1.0832
    assert psi([10, 0], [5, 5]) == 4.6043
    with pytest.raises(ValueError):
        psi([1, 2], [1, 2, 3])
    with pytest.raises(ValueError):
        psi([0, 0], [1, 1])


def test_levels():
    assert [level(x) for x in (0.0, 0.0999, 0.1, 0.2499, 0.25, 3.0)] == [
        "stable",
        "stable",
        "watch",
        "watch",
        "drift",
        "drift",
    ]


BASELINE = ["short"] * 50 + ["m" * 120] * 30 + ["l" * 500] * 20


def test_same_traffic_is_stable():
    monitor = DriftMonitor(BASELINE)
    assert monitor.check(list(BASELINE)) == {"length": (0.0, "stable")}


def test_longer_prompts_drift():
    monitor = DriftMonitor(BASELINE)
    now = ["short"] * 10 + ["m" * 120] * 30 + ["l" * 500] * 60
    assert monitor.check(now) == {"length": (1.0832, "drift")}


def topic(text):
    return "refund" if "refund" in text else "other"


def test_topics_drift_too():
    baseline = ["refund please"] * 20 + ["where is it"] * 80
    monitor = DriftMonitor(baseline, categorize=topic)
    report = monitor.check(["refund now"] * 60 + ["hello"] * 40)
    assert report["length"] == (0.0, "stable")
    assert report["category"][1] == "drift"
    assert report["category"][0] == psi([80, 20], [40, 60])


def test_a_new_topic_counts():
    def three(text):
        return text.split()[0]

    monitor = DriftMonitor(["a x"] * 50 + ["b x"] * 50, categorize=three)
    report = monitor.check(["a x"] * 40 + ["b x"] * 40 + ["c x"] * 20)
    assert report["category"] == (psi([50, 50, 0], [40, 40, 20]), "drift")
