from itertools import count, islice

import pytest
from stream import changes, readings, windows


class Counted:
    """An endless source that counts how many items were taken from it."""

    def __init__(self, make):
        self.taken = 0
        self._make = make

    def __iter__(self):
        for number in count():
            self.taken += 1
            yield self._make(number)


def test_readings_accept_spaces_and_signs():
    assert list(readings([" -3.5 \n", "1e2"])) == [-3.5, 100.0]


def test_readings_are_lazy():
    source = Counted(lambda n: "bad" if n == 0 else str(n))
    assert list(islice(readings(source), 2)) == [1.0, 2.0]
    assert source.taken == 3


def test_changes_compare_with_the_value_just_before():
    assert list(changes([1, 1, 2, 2, 1])) == [1, 2, 1]


def test_changes_always_give_the_first_value():
    assert list(changes([0, 0])) == [0]
    assert list(changes([])) == []


def test_changes_are_lazy():
    source = Counted(lambda n: n // 2)
    assert list(islice(changes(source), 2)) == [0, 1]
    assert source.taken == 3


def test_windows_slide_by_one():
    assert list(windows([1, 2, 3, 4], 3)) == [(1, 2, 3), (2, 3, 4)]


def test_windows_of_one_and_windows_larger_than_the_input():
    assert list(windows([1, 2], 1)) == [(1,), (2,)]
    assert list(windows([1, 2], 3)) == []


def test_windows_read_a_generator_only_once():
    assert list(windows((n for n in range(4)), 2)) == [(0, 1), (1, 2), (2, 3)]


def test_windows_are_lazy():
    source = Counted(lambda n: n)
    assert next(iter(windows(source, 3))) == (0, 1, 2)
    assert source.taken == 3


@pytest.mark.parametrize("size", [0, -2])
def test_a_bad_size_raises_at_the_call(size):
    with pytest.raises(ValueError):
        windows([1, 2], size)


def test_the_steps_compose():
    lines = ["20", "20", "n/a", "21", "22"]
    assert list(windows(changes(readings(lines)), 2)) == [(20.0, 21.0), (21.0, 22.0)]
