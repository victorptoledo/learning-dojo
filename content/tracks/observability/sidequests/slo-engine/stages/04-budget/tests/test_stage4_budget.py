import pytest
from slo import Slo, Store, alerts, budget, exclude, exclusions

DAY = 1440
NOW = 20 * DAY
WEEK = Slo("pay", "shop", "team", 99.0, window_days=7)


@pytest.fixture
def store(tmp_path):
    store = Store(tmp_path / "slo.db")
    yield store
    store.close()


def fill(store, first, last, good, total, name="pay"):
    """The same counts for every minute after `first`, up to `last`."""
    store.add([(name, minute, good, total) for minute in range(first + 1, last + 1)])


def test_stage4_nothing_recorded(store):
    assert budget(WEEK, store, NOW) == {
        "slo": "pay",
        "sli": None,
        "good": 0,
        "total": 0,
        "bad": 0,
        "remaining": 1,
        "days_left": None,
        "decision": "no data",
    }


def test_stage4_a_healthy_week(store):
    fill(store, NOW - 9 * DAY, NOW - 7 * DAY, 0, 1000)
    fill(store, NOW - 7 * DAY, NOW, 998, 1000)
    state = budget(WEEK, store, NOW)
    assert (state["sli"], state["total"], state["bad"]) == (99.8, 10_080_000, 20_160)
    assert (state["remaining"], state["days_left"], state["decision"]) == (0.8, None, "ship")


def test_stage4_overspent(store):
    fill(store, NOW - 7 * DAY, NOW, 970, 1000)
    state = budget(WEEK, store, NOW)
    assert (state["remaining"], state["days_left"], state["decision"]) == (-2.0, 0.0, "freeze")


def test_stage4_exactly_spent_is_nothing_left(store):
    half = Slo("pay", "shop", "team", 50.0, window_days=7)
    fill(store, NOW - 7 * DAY, NOW, 1, 2)
    state = budget(half, store, NOW)
    assert (state["remaining"], state["days_left"], state["decision"]) == (0, 0.0, "freeze")


def test_stage4_little_left_after_an_old_incident(store):
    fill(store, NOW - 7 * DAY, NOW, 1000, 1000)
    fill(store, NOW - 6 * DAY, NOW - 5 * DAY, 944, 1000)
    state = budget(WEEK, store, NOW)
    assert (state["remaining"], state["days_left"], state["decision"]) == (0.2, None, "careful")


def test_stage4_the_forecast_warns_early(store):
    fill(store, NOW - 7 * DAY, NOW - 2 * DAY, 1000, 1000)
    fill(store, NOW - 2 * DAY, NOW, 979, 1000)
    state = budget(WEEK, store, NOW)
    assert state["remaining"] == 0.4
    assert (state["days_left"], state["decision"]) == (2.0, "careful")


def test_stage4_excluded_minutes_do_not_count(store):
    fill(store, NOW - 7 * DAY, NOW, 1000, 1000)
    fill(store, NOW - 60, NOW, 0, 1000)
    assert alerts(WEEK, store, NOW)
    assert exclude(store, "pay", NOW - 60, NOW - 20, "ana", "agreed maintenance") == 1
    assert exclude(store, "pay", NOW - 30, NOW, "bo", "probe was broken") == 2
    assert store.window(WEEK, NOW, 61) == (1000, 1000)
    assert alerts(WEEK, store, NOW) == []
    assert budget(WEEK, store, NOW)["remaining"] == 1
    store.add([("pay", NOW - 5, 0, 5000)])
    assert store.window(WEEK, NOW, 61) == (1000, 1000)


def test_stage4_the_edges_of_an_exclusion(store):
    fill(store, 0, 10, 1, 1)
    fill(store, 0, 10, 1, 1, name="other")
    exclude(store, "pay", 3, 5, "ana", "why")
    assert store.window(WEEK, 3, 1) == (1, 1)
    assert store.window(WEEK, 5, 2) == (0, 0)
    assert store.window(WEEK, 6, 1) == (1, 1)
    assert store.window(Slo("other", "s", "t", 99.0), 10, 10) == (10, 10)


@pytest.mark.parametrize(
    ("first", "last", "by", "reason"),
    [(5, 5, "ana", "why"), (6, 5, "ana", "why"), (0, 1441, "ana", "why"), (0, 5, " ", "why"), (0, 5, "ana", "")],
)
def test_stage4_exclusions_need_an_author_a_reason_and_an_end(store, first, last, by, reason):
    with pytest.raises(ValueError):
        exclude(store, "pay", first, last, by, reason)
    assert exclusions(store, "pay", 10_000, 10_000) == []


def test_stage4_exclusions_on_the_record(tmp_path):
    first = Store(tmp_path / "a.db")
    exclude(first, "pay", 200, 1640, "ana", "late")
    exclude(first, "pay", 100, 110, "bo", "early")
    exclude(first, "other", 100, 110, "bo", "elsewhere")
    first.close()
    again = Store(tmp_path / "a.db")
    assert exclusions(again, "pay", 300, 200) == [
        {"id": 2, "first": 100, "last": 110, "by": "bo", "reason": "early"},
        {"id": 1, "first": 200, "last": 1640, "by": "ana", "reason": "late"},
    ]
    assert exclusions(again, "pay", 200, 90) == []
    again.close()
