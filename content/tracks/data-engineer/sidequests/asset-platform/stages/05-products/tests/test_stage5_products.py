"""Stage 5 contract: data products with versions, migrations and an owner who answers for them."""

from datetime import date

import pytest

from assets import check_release, migration_status, required_bump, review_products

V1 = {"id": "int", "amount": "int"}


def test_required_bump():
    assert required_bump(V1, V1) == "patch"
    assert required_bump(V1, {**V1, "currency": "str"}) == "minor"
    assert required_bump(V1, {"id": "int"}) == "major"
    assert required_bump(V1, {"id": "int", "amount": "decimal"}) == "major"


def release(version, schema):
    return {"version": version, "schema": schema}


def test_check_release():
    assert check_release(
        release("1.4.2", V1), release("1.5.0", {**V1, "c": "str"})
    ) == {
        "required": "minor",
        "declared": "minor",
        "ok": True,
    }
    assert check_release(release("1.4.2", V1), release("1.4.3", {"id": "int"})) == {
        "required": "major",
        "declared": "patch",
        "ok": False,
    }
    assert check_release(release("1.4.2", V1), release("2.0.0", V1))["ok"] is True
    with pytest.raises(ValueError, match="must grow"):
        check_release(release("1.4.2", V1), release("1.4.2", V1))
    with pytest.raises(ValueError):
        check_release(release("1.4", V1), release("1.5.0", V1))


def test_migration_status():
    consumers = {"finance": 2, "growth": 1, "ml": 1}
    before = migration_status(consumers, 2, date(2026, 6, 30), date(2026, 6, 1))
    assert before == {
        "migrated": ["finance"],
        "pending": ["growth", "ml"],
        "overdue": [],
        "can_retire": False,
    }
    after = migration_status(consumers, 2, date(2026, 6, 30), date(2026, 7, 1))
    assert after["overdue"] == ["growth", "ml"]
    assert (
        migration_status({"finance": 2}, 2, date(2026, 6, 30), date(2026, 7, 1))[
            "can_retire"
        ]
        is True
    )


def test_review_products():
    products = [
        {
            "name": "orders",
            "owner": "sales-data",
            "consumers": ["finance"],
            "inputs": [],
            "slo": "daily by 06:00",
        },
        {
            "name": "churn",
            "owner": "",
            "consumers": ["growth"],
            "inputs": ["orders", "sessions"],
            "slo": "weekly",
        },
        {"name": "legacy_kpis", "owner": "bi", "consumers": [], "inputs": ["orders"]},
    ]
    assert review_products(products) == [
        ("churn", "no-owner"),
        ("churn", "unknown-input:sessions"),
        ("legacy_kpis", "no-consumers"),
        ("legacy_kpis", "no-slo"),
    ]
