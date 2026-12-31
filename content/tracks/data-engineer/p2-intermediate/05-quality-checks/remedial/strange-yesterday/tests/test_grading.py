from datetime import date, timedelta

import pytest
from volume import Finding, Range, bad_days, check, expected

DAY = date(2031, 6, 30)


def mondays(*counts):
    """The first number is one week before DAY, the next one two weeks, and so on. None is a gap."""
    return {DAY - timedelta(weeks=i): count for i, count in enumerate(counts, start=1) if count is not None}


def test_the_range():
    assert expected(mondays(1000, 1010, 990), DAY) == Range(850, 1150)
    assert expected(mondays(100, 140, 100, 180), DAY) == Range(30, 210)
    assert expected(mondays(2, 2, 2), DAY) == Range(0, 5)


def test_one_crazy_day_does_not_disturb():
    assert expected(mondays(1000, 1000, 50_000, 1000), DAY) == Range(850, 1150)


def test_only_the_same_weekday_and_only_some_weeks():
    counts = {DAY - timedelta(days=i): 5 for i in range(1, 7)}
    assert expected(counts, DAY) is None
    assert expected(mondays(100, 100, None, None, 100), DAY) is None
    assert expected(mondays(100, 100, None, None, 100), DAY, weeks=5) == Range(85, 115)
    assert expected(mondays(100, 100, 100, 100, 9, 9, 9, 9), DAY) == Range(85, 115)


@pytest.mark.parametrize(
    ("count", "status", "text"),
    [
        (849, "low", "849 rows, expected 850 to 1150"),
        (850, "ok", "850 rows"),
        (1150, "ok", "1150 rows"),
        (1151, "high", "1151 rows, expected 850 to 1150"),
        (0, "missing", "no rows, expected 850 to 1150"),
        (None, "missing", "no rows, expected 850 to 1150"),
    ],
)
def test_every_status(count, status, text):
    counts = mondays(1000, 1000, 1000)
    if count is not None:
        counts[DAY] = count
    assert check(counts, DAY) == Finding(DAY, status, text)


def test_zero_can_be_normal():
    counts = mondays(0, 0, 0)
    assert check(counts | {DAY: 0}, DAY) == Finding(DAY, "ok", "0 rows")
    assert check(counts, DAY).status == "missing"


def test_we_do_not_know():
    assert check({}, DAY) == Finding(DAY, "unknown", "not enough history")
    assert check({DAY: 5}, DAY).status == "unknown"


def test_broken_must_not_become_normal():
    counts = mondays(1000, 1000, 1000, 1000)
    broken = [DAY + timedelta(weeks=i) for i in range(2)]
    counts |= dict.fromkeys(broken, 100)
    before = dict(counts)
    findings = bad_days(counts, DAY, DAY + timedelta(days=7))
    assert [f.day for f in findings if f.status == "low"] == broken
    assert len(findings) == 2
    assert counts == before


def test_a_range_of_days():
    counts = {DAY + timedelta(days=i): 1000 for i in range(-28, 7)}
    counts[DAY] = 5000
    del counts[DAY + timedelta(days=2)]
    findings = bad_days(counts, DAY - timedelta(days=28), DAY + timedelta(days=6))
    assert [(f.day - DAY, f.status) for f in findings] == [(timedelta(0), "high"), (timedelta(days=2), "missing")]
    assert bad_days(counts, DAY + timedelta(days=2), DAY + timedelta(days=1)) == []
