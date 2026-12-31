from math import inf

import pytest
from reading import increase, quantile, rate, total_rate


def test_which_samples():
    samples = [(0, 0), (10, 1), (20, 3), (30, 7), (40, 15)]
    assert increase(samples, 0, 30) == 6
    assert increase(samples, 5, 35) == 6
    assert increase(samples, 10, 30) == 4
    assert increase(samples, -1, 100) == 15
    assert rate(samples, 0, 30) == pytest.approx(0.3)


def test_too_few():
    for samples in ([], [(5, 9)], [(0, 1), (5, 9)]):
        assert increase(samples, 0, 10) is None
        assert rate(samples, 0, 10) is None


def test_starting_again():
    assert increase([(1, 5), (2, 0), (3, 0), (4, 2), (5, 1)], 0, 9) == 3
    assert increase([(1, 5), (2, 5), (3, 5)], 0, 9) == 0
    assert increase([(1, 100), (2, 40)], 0, 9) == 40


def test_first_rate_then_sum():
    healthy = [(t, 1000 + t) for t in range(0, 101, 10)]
    restarted = [(t, 5000 + t if t < 50 else t - 50) for t in range(0, 101, 10)]
    fresh = [(100, 7)]
    assert total_rate([healthy, restarted, fresh], -1, 100) == pytest.approx(1 + 0.9)
    added = [(t, a + b) for (t, a), (_, b) in zip(healthy, restarted, strict=True)]
    assert rate(added, -1, 100) > 10, "this is the famous mistake"
    assert total_rate([], 0, 1) == 0


BUCKETS = {0.1: 20, 0.5: 60, 1.0: 90, inf: 100}


@pytest.mark.parametrize(("q", "expected"), [(0.1, 0.05), (0.2, 0.1), (0.4, 0.3), (0.6, 0.5), (0.75, 0.75), (0.9, 1.0), (0.95, 1.0), (1, 1.0)])
def test_quantiles(q, expected):
    assert quantile(q, BUCKETS) == pytest.approx(expected)
    assert quantile(q, dict(reversed(BUCKETS.items()))) == pytest.approx(expected)


def test_empty_buckets():
    assert quantile(0.5, {1: 0, 2: 0, 3: 4, inf: 4}) == pytest.approx(2.5)
    assert quantile(0.5, {1: 2, 2: 2, 3: 4, inf: 4}) == pytest.approx(1)
    assert quantile(0.5, {1: 0, inf: 0}) is None
    assert quantile(0.5, {1: 0, inf: 3}) == 1


@pytest.mark.parametrize(("q", "buckets"), [(0, BUCKETS), (1.1, BUCKETS), (-1, BUCKETS), (99, BUCKETS), (0.5, {1: 5}), (0.5, {})])
def test_wrong_questions(q, buckets):
    with pytest.raises(ValueError):
        quantile(q, buckets)
