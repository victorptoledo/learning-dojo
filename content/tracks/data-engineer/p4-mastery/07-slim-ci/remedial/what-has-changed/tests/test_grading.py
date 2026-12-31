import math

import pytest
from datadiff import Diff, diff, report


def rows(*values, column="v"):
    return [{"id": i, column: value} for i, value in enumerate(values, start=1)]


def test_rows_that_came_and_went():
    result = diff([{"d": "b", "n": 2, "x": 0}, {"d": "a", "n": 9, "x": 0}, {"d": "a", "n": 1, "x": 0}], [{"d": "b", "n": 3, "x": 0}, {"d": "a", "n": 1, "x": 0}], ["d", "n"])
    assert result == Diff(added=[("b", 3)], removed=[("a", 9), ("b", 2)], same=1)
    assert report(result) == "1 row added, 2 rows removed, 0 rows changed, 1 row the same"


@pytest.mark.parametrize(
    ("a", "b", "same"),
    [(5, 5.0, True), (5, "5", False), (1, True, False), (0, False, False), (None, None, True), (None, 0, False), (None, "", False), ("a", "A", False), (0.1 + 0.2, 0.3, False), (math.inf, math.inf, True)],
)
def test_when_two_values_are_the_same(a, b, same):
    assert diff(rows(a), rows(b), ["id"]).same == same


def test_a_tolerance():
    result = diff(rows(1.0, 1.0, 1, "1", None), rows(1.01, 1.02, 1.01, "1.01", 0), ["id"], tolerance=0.015)
    assert result.changed == {"v": [(2,), (4,), (5,)]}


def test_columns_that_came_and_went():
    before = [{"id": 1, "zip": "1", "b": 1, "a": 1}]
    after = [{"id": 1, "a": 2, "b": 2, "y": 0, "city": "x"}]
    result = diff(before, after, ["id"])
    assert (result.new_columns, result.lost_columns) == (["city", "y"], ["zip"])
    assert list(result.changed) == ["b", "a"]
    assert report(result) == "\n".join(
        ["0 rows added, 0 rows removed, 1 row changed, 0 rows the same", "column added: city, y", "column lost: zip", "b: 1 row, for example 1", "a: 1 row, for example 1"]
    )


def test_a_row_counts_once_and_three_examples_are_enough():
    before = [{"day": "2031-05-01", "n": n, "a": 0, "b": 0} for n in range(1, 8)]
    after = [row | {"a": int(row["n"] > 2), "b": int(row["n"] > 5)} for row in before]
    result = diff(before, after, ["day", "n"])
    assert result.same == 2
    assert report(result).splitlines() == [
        "0 rows added, 0 rows removed, 5 rows changed, 2 rows the same",
        "a: 5 rows, for example 2031-05-01/3, 2031-05-01/4, 2031-05-01/5",
        "b: 2 rows, for example 2031-05-01/6, 2031-05-01/7",
    ]


def test_nothing_has_changed():
    assert report(diff(rows(1, 2), rows(1, 2)[::-1], ["id"])) == "no differences"
    assert report(diff([], [], ["id"])) == "no differences"


def test_an_empty_table():
    assert diff([], rows(1, 2), ["id"]) == Diff(added=[(1,), (2,)])
    assert diff(rows(1), [], ["id"]) == Diff(removed=[(1,)])


def test_a_key_that_is_no_key():
    double = [{"id": 1, "v": 1}, {"id": 1, "v": 1}]
    for before, after in [(double, rows(1)), (rows(1), double)]:
        with pytest.raises(ValueError):
            diff(before, after, ["id"])
