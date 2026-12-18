"""Stage 5 contract: decide from production numbers whether a new prompt really is better."""

import pytest

from harness import decide, sample_size, two_proportion_test, wilson_interval


def test_wilson_interval():
    assert wilson_interval(45, 50) == (0.7864, 0.9565)
    assert wilson_interval(0, 10) == (0.0, 0.2775)
    assert wilson_interval(0, 0) == (0.0, 1.0)
    low, high = wilson_interval(10, 10)
    assert high == 1.0 and low < 1.0


def test_two_proportion_test():
    assert two_proportion_test(400, 1000, 450, 1000) == (2.262, 0.0237)
    assert two_proportion_test(40, 100, 45, 100) == (0.715, 0.4745)
    assert two_proportion_test(450, 1000, 400, 1000) == (-2.262, 0.0237)
    assert two_proportion_test(0, 10, 0, 10) == (0.0, 1.0)


def test_sample_size():
    assert sample_size(0.40, 0.05) == 1531
    assert sample_size(0.10, 0.02) == 3839
    assert sample_size(0.40, 0.10) < sample_size(0.40, 0.05)


@pytest.mark.parametrize(
    ("numbers", "verdict"),
    [
        ((400, 1000, 450, 1000, 1000), "ship"),
        ((450, 1000, 400, 1000, 1000), "roll back"),
        ((40, 100, 45, 100, 100), "keep testing"),
        ((400, 1000, 450, 1000, 1531), "keep testing"),
    ],
)
def test_decide(numbers, verdict):
    assert decide(*numbers) == verdict
