import pytest
from estimate import Kept, error_ratio, percentile, total

KEPT = [Kept(3.0, 1.0, error=True)] * 5 + [Kept(0.1, 0.05)] * 5


def test_half_of_them_fail():
    assert total(KEPT) == pytest.approx(105)
    assert error_ratio(KEPT) == pytest.approx(5 / 105)
    assert percentile(KEPT, 50) == 0.1
