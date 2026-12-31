import pytest
from use import Reading, Use, report, use, verdict


def test_the_numbers():
    readings = [Reading(100, 50, 2, 7), Reading(110, 58, 0, 7), Reading(130, 62, 4, 10)]
    numbers = use(readings, size=2)
    assert numbers.average == pytest.approx(12 / 30 / 2)
    assert numbers.peak == pytest.approx(0.4)
    assert numbers.waiting == pytest.approx(2)
    assert numbers.errors == pytest.approx(6)


@pytest.mark.parametrize(
    "readings",
    [[], [Reading(0, 0, 0)], [Reading(0, 0, 0), Reading(0, 1, 0)], [Reading(0, 5, 0), Reading(1, 4, 0)], [Reading(0, 0, 0, 9), Reading(1, 1, 0, 0)], [Reading(0, 0, 0), Reading(5, 5, 0), Reading(3, 6, 0)]],
)
def test_readings_that_make_no_sense(readings):
    with pytest.raises(ValueError):
        use(readings, 1)


@pytest.mark.parametrize(
    ("numbers", "expected"),
    [
        (Use(0.1, 0.1, 0, 0.1), "failing"),
        (Use(0.9, 0.9, 0.1, 0), "full"),
        (Use(1.0, 1.0, 0, 0), "fine"),
        (Use(0.49, 1.0, 1, 0), "blocked"),
        (Use(0.49, 0.95, 0.9, 0), "bursts"),
        (Use(0.5, 0.6, 5, 0), "fine"),
        (Use(0.89, 0.9, 5, 0), "bursts"),
        (Use(0, 0, 0, 0), "fine"),
    ],
)
def test_verdicts(numbers, expected):
    assert verdict(numbers) == expected


def test_the_worst_first():
    def pair(busy, waiting, errors=0):
        return [Reading(0, 0, waiting), Reading(100, busy, waiting, errors)], 1

    resources = {"b": pair(10, 2), "c": pair(95, 1), "z": pair(20, 0, 3), "ok": pair(80, 0), "a": pair(20, 9), "d": pair(100, 2)}
    assert report(resources) == [
        "z: failing (20% busy, 0.0 waiting)",
        "c: full (95% busy, 1.0 waiting)",
        "d: full (100% busy, 2.0 waiting)",
        "a: blocked (20% busy, 9.0 waiting)",
        "b: blocked (10% busy, 2.0 waiting)",
    ]
    assert report({}) == []
