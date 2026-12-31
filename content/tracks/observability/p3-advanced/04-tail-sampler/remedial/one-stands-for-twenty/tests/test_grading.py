import random

import pytest
from estimate import Kept, error_bar, error_ratio, mean, percentile, probability_for, safe, total, weight


def test_weights():
    assert weight(Kept(1, 0.25)) == 4
    assert weight(Kept(1, 1)) == 1
    for wrong in (0, -0.5, 1.01):
        with pytest.raises(ValueError):
            weight(Kept(1, wrong))
        with pytest.raises(ValueError):
            total([Kept(1, 1), Kept(1, wrong)])


def test_nothing():
    assert (total([]), error_ratio([]), error_bar([])) == (0, 0.0, 0)
    assert mean([]) is None
    assert percentile([], 50) is None
    assert not safe([], 50)


def test_the_average():
    assert mean([Kept(10, 1), Kept(1, 0.1)]) == pytest.approx(20 / 11)


def test_percentiles():
    kept = [Kept(9, 1), Kept(1, 0.5), Kept(5, 0.25), Kept(7, 1 / 3)]
    assert [percentile(kept, p) for p in (0.1, 20, 20.1, 60, 61, 90, 91, 100)] == [1, 1, 5, 5, 7, 7, 9, 9]
    assert percentile([Kept(i, 0.1) for i in range(1, 11)], 70) == 7


def test_the_error_bar():
    assert error_bar([Kept(1, 1)] * 100) == 0
    assert error_bar([Kept(1, 0.5)]) == pytest.approx(2**0.5)
    assert error_bar([Kept(1, 0.01)] * 4) == pytest.approx((4 * 9900) ** 0.5)


def test_the_estimate_is_near_the_truth():
    rng = random.Random(10)
    everything = [(rng.expovariate(1), rng.random() < 0.02) for _ in range(40_000)]
    kept = []
    for duration, error in everything:
        probability = 1.0 if error or duration > 4 else 0.05
        if rng.random() < probability:
            kept.append(Kept(duration, probability, error))
    assert len(kept) < 4000
    assert abs(total(kept) - 40_000) < 4 * error_bar(kept)
    assert 500 < error_bar(kept) < 1200
    assert error_ratio(kept) == pytest.approx(0.02, abs=0.004)
    assert mean(kept) == pytest.approx(1, abs=0.1)
    assert percentile(kept, 99) == pytest.approx(4.6, abs=0.3)
    assert sum(k.error for k in kept) / len(kept) > 0.2, "this is what the dashboard would show"


def test_a_budget():
    assert probability_for(1000, 10) == 0.01
    assert probability_for(5, 10) == 1
    assert probability_for(0, 10) == 1


def test_only_a_rumour():
    kept = [Kept(i, 0.5) for i in range(1, 51)]
    assert not safe(kept, 99)
    assert safe(kept, 82)
    assert not safe(kept, 84)
    assert safe([Kept(1, 0.5)] * 10, 99)
