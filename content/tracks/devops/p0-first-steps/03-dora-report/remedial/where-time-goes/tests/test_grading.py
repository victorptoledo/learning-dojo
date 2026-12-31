from datetime import datetime, timedelta

import pytest

from stages import Change, bottleneck, stage_hours

START = datetime(2026, 11, 2, 9)


def change(coding: float, review: float, release: float) -> Change:
    opened = START + timedelta(hours=coding)
    approved = opened + timedelta(hours=review)
    return Change(START, opened, approved, approved + timedelta(hours=release))


def test_uses_the_median_of_an_odd_and_an_even_number():
    odd = [change(1, 2, 1), change(1, 40, 1), change(1, 3, 1)]
    assert stage_hours(odd)["review"] == pytest.approx(3)
    even = [change(1, 2, 1), change(2, 4, 1)]
    assert stage_hours(even) == pytest.approx({"coding": 1.5, "review": 3, "release": 1})


def test_the_stages_come_in_order():
    assert list(stage_hours([change(1, 2, 3)])) == ["coding", "review", "release"]


def test_counts_whole_days():
    assert stage_hours([change(1, 1, 60)])["release"] == pytest.approx(60)


def test_finds_the_bottleneck():
    assert bottleneck([change(5, 1, 1)]) == "coding"
    assert bottleneck([change(1, 5, 1)]) == "review"
    assert bottleneck([change(1, 5, 1), change(1, 2, 9), change(1, 2, 9)]) == "release"


def test_the_earlier_stage_wins_a_tie():
    assert bottleneck([change(1, 4, 4)]) == "review"


def test_no_changes_is_an_error():
    with pytest.raises(ValueError):
        stage_hours([])
    with pytest.raises(ValueError):
        bottleneck([])
