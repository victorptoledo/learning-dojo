"""Stage 4 contract: what the warehouse costs, who spends it, and what to switch off."""

from datetime import date

import pytest

from assets import (
    GIB,
    MIB,
    TIB,
    billed_bytes,
    cost_by_team,
    pricing_choice,
    query_cost,
    storage_cost,
    unused_tables,
)


def test_billed_bytes():
    assert billed_bytes(0) == 0
    assert billed_bytes(1) == 10 * MIB
    assert billed_bytes(10 * MIB + 1) == 11 * MIB
    assert billed_bytes(3 * GIB) == 3 * GIB


def test_query_cost():
    assert query_cost(TIB, 6.25) == 6.25
    assert query_cost(5 * GIB, 6.25) == pytest.approx(0.0305, abs=1e-4)


def test_cost_by_team_most_expensive_first():
    queries = [
        {"team": "growth", "bytes": 3 * TIB},
        {"team": "finance", "bytes": TIB // 4},
        {"team": "growth", "bytes": 1},
        {"team": "ops", "bytes": 0},
    ]
    assert list(cost_by_team(queries, 6.25).items()) == [
        ("growth", 18.75),
        ("finance", 1.56),
        ("ops", 0.0),
    ]


TABLES = {
    "orders": {"bytes": 500 * GIB},
    "orders_backup_2024": {"bytes": 2048 * GIB},
    "tmp_ana": {"bytes": 10 * GIB},
    "customers": {"bytes": 20 * GIB},
}
QUERIES = [
    {"table": "orders", "day": date(2026, 3, 1)},
    {"table": "customers", "day": date(2026, 1, 1)},
    {"table": "tmp_ana", "day": date(2025, 12, 1)},
]


def test_unused_tables():
    today = date(2026, 3, 31)
    assert unused_tables(TABLES, QUERIES, today) == ["orders_backup_2024", "tmp_ana"]
    assert unused_tables(TABLES, QUERIES, today, days=89) == [
        "customers",
        "orders_backup_2024",
        "tmp_ana",
    ]


def test_storage_cost():
    assert storage_cost(TABLES, ["orders_backup_2024", "tmp_ana"], 0.02) == 41.16


def test_pricing_choice():
    assert pricing_choice(400 * TIB, 6.25, 100, 0.04) == ("on_demand", 2500.0, 2920.0)
    assert pricing_choice(600 * TIB, 6.25, 100, 0.04) == ("capacity", 3750.0, 2920.0)
