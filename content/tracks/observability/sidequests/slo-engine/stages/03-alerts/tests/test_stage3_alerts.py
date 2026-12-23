import pytest
from slo import Slo, Store, alerts, burn_rate

NOW = 50_000


@pytest.fixture
def store(tmp_path):
    store = Store(tmp_path / "slo.db")
    yield store
    store.close()


def fill(store, first, last, good, total, name="pay"):
    """The same counts for every minute after `first`, up to `last`."""
    store.add([(name, minute, good, total) for minute in range(first + 1, last + 1)])


def slo(objective=99.9, **more):
    return Slo("pay", "shop", "team", objective, **more)


def windows(found):
    return [(alert["window"], alert["action"]) for alert in found]


def test_stage3_burn_rate(store):
    fill(store, NOW - 10, NOW, 98, 100)
    assert burn_rate(slo(), store, NOW, 10) == pytest.approx(20)
    assert burn_rate(slo(98.0), store, NOW, 10) == pytest.approx(1)
    assert burn_rate(slo(), store, NOW - 10, 10) is None
    assert alerts(slo(), store, NOW - 10) == []


def test_stage3_a_severe_incident_pages(store):
    fill(store, NOW - 4320, NOW - 30, 1000, 1000)
    fill(store, NOW - 30, NOW, 950, 1000)
    assert alerts(slo(), store, NOW) == [
        {
            "slo": "pay",
            "action": "page",
            "owner": "team",
            "window": 60,
            "burn_rate": 25.0,
            "limit": 14.4,
        }
    ]


def test_stage3_it_stops_soon_after_the_recovery(store):
    fill(store, NOW - 4320, NOW - 40, 1000, 1000)
    fill(store, NOW - 40, NOW - 5, 950, 1000)
    fill(store, NOW - 5, NOW, 1000, 1000)
    assert alerts(slo(), store, NOW) == []
    assert windows(alerts(slo(), store, NOW - 5)) == [(60, "page")]


def test_stage3_a_slow_leak_is_a_ticket(store):
    fill(store, NOW - 4320, NOW, 9980, 10_000)
    assert windows(alerts(slo(), store, NOW)) == [(4320, "ticket")]


def test_stage3_everything_at_once(store):
    fill(store, NOW - 4320, NOW, 900, 1000)
    assert windows(alerts(slo(), store, NOW)) == [(60, "page"), (360, "page"), (4320, "ticket")]


def test_stage3_limits_follow_the_window_of_the_slo(store):
    fill(store, NOW - 4320, NOW, 995, 1000)
    assert windows(alerts(slo(), store, NOW)) == [(4320, "ticket")]
    week = alerts(slo(window_days=7), store, NOW)
    assert [alert["limit"] for alert in week] == [3.36, 1.4, 0.23]


def test_stage3_the_limit_itself_is_no_alert(store):
    half = slo(50.0, window_days=30)
    fill(store, NOW - 4320, NOW, 50, 100)
    assert alerts(half, store, NOW) == []


def test_stage3_few_events_do_not_page(store):
    fill(store, NOW - 4320, NOW, 1, 1)
    store.add([("pay", NOW - 2, 0, 1)])
    assert windows(alerts(slo(), store, NOW)) == [(60, "page")]
    assert alerts(slo(min_bad=2), store, NOW) == []


def test_stage3_slices_count_minutes(store):
    probe = slo(kind="slices", slice_good=100, min_bad=3)
    fill(store, NOW - 4320, NOW, 1, 1)
    fill(store, NOW - 2, NOW, 0, 1000)
    assert alerts(probe, store, NOW) == []
    fill(store, NOW - 3, NOW, 0, 1)
    assert windows(alerts(probe, store, NOW)) == [(60, "page"), (360, "page")]
