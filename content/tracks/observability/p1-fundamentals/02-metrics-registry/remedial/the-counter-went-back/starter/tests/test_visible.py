from math import inf

import pytest
from reading import increase, quantile, rate


def test_a_new_start():
    samples = [(10, 9000), (20, 9004), (30, 3), (40, 5)]
    assert increase(samples, 0, 40) == 9
    assert rate(samples, 0, 40) == 0.3


def test_the_middle():
    assert quantile(0.5, {0.1: 0, 0.5: 10, inf: 10}) == pytest.approx(0.3)
