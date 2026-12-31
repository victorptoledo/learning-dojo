import pytest
from judge import agreement


def test_a_judge_who_likes_everything():
    result = agreement([True] * 19 + [False], [True] * 20)
    assert result.rate == pytest.approx(0.95)
    assert result.kappa == pytest.approx(0)
    assert result.too_kind == [19]
