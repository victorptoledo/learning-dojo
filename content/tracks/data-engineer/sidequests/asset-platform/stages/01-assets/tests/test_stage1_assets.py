"""Stage 1 contract: assets with daily partitions, and a plan of what is missing or stale."""

from datetime import date

import pytest

from assets import Asset, Platform

TODAY = date(2026, 3, 4)
START = date(2026, 3, 1)


def shop():
    return Platform(
        [
            Asset("revenue_by_country", ["daily_orders", "countries"]),
            Asset("daily_orders", ["raw_orders"], daily_from=START),
            Asset("raw_orders", daily_from=START),
            Asset("countries"),
        ]
    )


def test_partitions_are_whole_days_up_to_yesterday():
    assert Asset("x", daily_from=START).partitions(TODAY) == [
        "2026-03-01",
        "2026-03-02",
        "2026-03-03",
    ]
    assert Asset("x", daily_from=TODAY).partitions(TODAY) == []
    assert Asset("x").partitions(TODAY) == [None]


def test_order_puts_upstream_first_then_by_name():
    assert shop().order == [
        "countries",
        "raw_orders",
        "daily_orders",
        "revenue_by_country",
    ]


def test_bad_graphs():
    with pytest.raises(ValueError, match="duplicate"):
        Platform([Asset("a"), Asset("a")])
    with pytest.raises(ValueError, match="unknown asset 'b'"):
        Platform([Asset("a", ["b"])])
    with pytest.raises(ValueError, match="cycle between a, b"):
        Platform([Asset("a", ["b"]), Asset("b", ["a"]), Asset("c")])
    with pytest.raises(ValueError, match="starts before its upstream"):
        Platform([Asset("a", daily_from=TODAY), Asset("b", ["a"], daily_from=START)])


def test_upstream_keys_follow_the_partition_mapping():
    platform = shop()
    assert platform.upstream_keys("daily_orders", "2026-03-02", TODAY) == [
        ("raw_orders", "2026-03-02")
    ]
    assert platform.upstream_keys("revenue_by_country", None, TODAY) == [
        ("daily_orders", "2026-03-01"),
        ("daily_orders", "2026-03-02"),
        ("daily_orders", "2026-03-03"),
        ("countries", None),
    ]


def test_an_empty_platform_plans_everything():
    assert shop().plan({}, TODAY) == [
        ("countries", None),
        ("raw_orders", "2026-03-01"),
        ("raw_orders", "2026-03-02"),
        ("raw_orders", "2026-03-03"),
        ("daily_orders", "2026-03-01"),
        ("daily_orders", "2026-03-02"),
        ("daily_orders", "2026-03-03"),
        ("revenue_by_country", None),
    ]


def up_to_date():
    state = {("countries", None): 1}
    t = 2
    for d in ("01", "02", "03"):
        state[("raw_orders", f"2026-03-{d}")] = t
        state[("daily_orders", f"2026-03-{d}")] = t + 1
        t += 2
    state[("revenue_by_country", None)] = t
    return state


def test_nothing_to_do_when_up_to_date():
    assert shop().plan(up_to_date(), TODAY) == []


def test_a_new_day_runs_only_what_it_touches():
    assert shop().plan(up_to_date(), date(2026, 3, 5)) == [
        ("raw_orders", "2026-03-04"),
        ("daily_orders", "2026-03-04"),
        ("revenue_by_country", None),
    ]


def test_a_rematerialized_upstream_makes_its_downstream_stale():
    state = up_to_date()
    state[("raw_orders", "2026-03-02")] = 100
    assert shop().plan(state, TODAY) == [
        ("daily_orders", "2026-03-02"),
        ("revenue_by_country", None),
    ]
    state = up_to_date()
    state[("countries", None)] = 100
    assert shop().plan(state, TODAY) == [("revenue_by_country", None)]
