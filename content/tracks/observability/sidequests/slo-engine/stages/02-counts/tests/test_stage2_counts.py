import pytest
from slo import Slo, Store

EVENTS = Slo("pay", "shop", "me", 99.0)
SLICES = Slo("pay", "shop", "me", 99.0, kind="slices", slice_good=95.0)


@pytest.fixture
def store(tmp_path):
    store = Store(tmp_path / "slo.db")
    yield store
    store.close()


def fill(store, first, last, good, total, name="pay"):
    """The same counts for every minute after `first`, up to `last`."""
    store.add([(name, minute, good, total) for minute in range(first + 1, last + 1)])


def test_stage2_windows_include_their_end(store):
    store.add([("pay", 10, 1, 1), ("pay", 11, 10, 20), ("pay", 15, 100, 300), ("pay", 16, 5, 5)])
    assert store.window(EVENTS, 15, 5) == (110, 320)
    assert store.window(EVENTS, 15, 4) == (100, 300)
    assert store.window(EVENTS, 100, 5) == (0, 0)


def test_stage2_objectives_are_separate(store):
    store.add([("pay", 1, 1, 2), ("other", 1, 5, 5), ("other", 9, 5, 5)])
    assert store.window(EVENTS, 5, 5) == (1, 2)
    assert store.latest("pay") == 1
    assert store.latest("other") == 9
    assert store.latest("nobody") is None


def test_stage2_a_minute_sent_again_is_replaced(store):
    store.add([("pay", 1, 1, 2)])
    store.add(iter([("pay", 1, 4, 10), ("pay", 2, 1, 1)]))
    assert store.window(EVENTS, 2, 2) == (5, 11)


@pytest.mark.parametrize(("good", "total"), [(3, 2), (-1, 2)])
def test_stage2_all_or_nothing(store, good, total):
    with pytest.raises(ValueError):
        store.add([("pay", 1, 1, 1), ("pay", 2, good, total)])
    assert store.window(EVENTS, 5, 5) == (0, 0)


def test_stage2_slices(store):
    store.add(
        [
            ("pay", 1, 95, 100),
            ("pay", 2, 94, 100),
            ("pay", 3, 0, 0),
            ("pay", 4, 1, 1),
            ("pay", 5, 0, 10_000),
        ]
    )
    assert store.window(SLICES, 5, 5) == (2, 4)
    assert store.window(EVENTS, 5, 5) == (190, 10_201)


def test_stage2_slices_all_good(store):
    strict = Slo("pay", "shop", "me", 99.0, kind="slices", slice_good=100)
    store.add([("pay", 1, 999, 1000), ("pay", 2, 7, 7)])
    assert store.window(strict, 2, 2) == (1, 2)


def test_stage2_the_data_stays_in_the_file(tmp_path):
    first = Store(tmp_path / "a.db")
    first.add([("pay", 1, 1, 2)])
    first.close()
    again = Store(tmp_path / "a.db")
    assert again.window(EVENTS, 1, 1) == (1, 2)
    again.close()


def test_stage2_a_month_of_minutes_is_quick(store):
    fill(store, 0, 43_200, 999, 1000)
    assert store.window(EVENTS, 43_200, 43_200) == (43_156_800, 43_200_000)
