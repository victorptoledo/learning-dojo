import pytest
from luck import compare


def test_three_more_can_be_luck():
    a = {f"c{i:03}": i < 80 for i in range(100)}
    b = {f"c{i:03}": i < 83 for i in range(100)}
    result = compare(a, b)
    assert result.better == ["c080", "c081", "c082"]
    assert result.chance == pytest.approx(0.25)
    assert result.verdict == "cannot say"
