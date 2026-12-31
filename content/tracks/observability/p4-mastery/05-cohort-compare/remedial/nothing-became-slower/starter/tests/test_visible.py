import pytest
from mix import explain, verdict


def test_more_reports():
    before = {"start": (900, 50.0), "report": (100, 1000.0)}
    after = {"start": (700, 50.0), "report": (300, 1000.0)}
    result = explain(before, after)
    assert (result.before, result.after) == pytest.approx((145, 335))
    assert result.real == 0
    assert verdict(result, limit=20) == "other requests (+190.0)"
