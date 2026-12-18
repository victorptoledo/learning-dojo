"""Stage 3 contract: catch broken data before consumers do: volume, schema and distribution."""

import math

import pytest

from assets import drift_level, psi, schema_drift, volume_anomalies


def test_volume_anomalies_use_a_robust_score():
    counts = [100, 102, 98, 101, 99, 103, 100, 240, 101, 0]
    assert volume_anomalies(counts) == [(7, 240, 94.43), (9, 0, -34.06)]
    assert volume_anomalies(counts, threshold=100) == []
    assert volume_anomalies(counts[:7]) == []


def test_a_flat_history():
    assert volume_anomalies([5] * 7 + [5]) == []
    found = volume_anomalies([5] * 7 + [6])
    assert found[0][:2] == (7, 6) and found[0][2] == math.inf


def test_schema_drift():
    old = {"id": "int", "amount": "int", "email": "str"}
    new = {"id": "int", "amount": "decimal", "country": "str"}
    assert schema_drift(old, new) == {
        "added": ["country"],
        "removed": ["email"],
        "retyped": [("amount", "int", "decimal")],
        "breaking": True,
    }
    assert schema_drift(old, {**old, "extra": "str"})["breaking"] is False


def test_psi():
    base = {"PT": 50, "BR": 30, "ES": 20}
    assert psi(base, base) == 0.0
    assert psi(base, {"PT": 30, "BR": 30, "ES": 40}) == 0.2408
    assert psi({"a": 90, "b": 10}, {"a": 50, "c": 50}) == 5.1829
    with pytest.raises(ValueError):
        psi({}, base)


@pytest.mark.parametrize(
    ("value", "level"),
    [
        (0.0, "stable"),
        (0.0999, "stable"),
        (0.1, "moderate"),
        (0.2408, "moderate"),
        (0.25, "significant"),
    ],
)
def test_drift_levels(value, level):
    assert drift_level(value) == level
