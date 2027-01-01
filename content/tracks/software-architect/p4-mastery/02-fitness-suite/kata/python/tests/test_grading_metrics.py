import pytest
from fitness.metrics import measure
from fitness.package_metrics import PackageMetrics


def assert_metrics(actual: PackageMetrics, ca: int, ce: int, i: float, a: float, d: float) -> None:
    assert (actual.afferent, actual.efferent) == (ca, ce), f"Ca and Ce of {actual.package}"
    found = (actual.instability, actual.abstractness, actual.distance)
    assert found == pytest.approx((i, a, d)), f"I, A and D of {actual.package}"


def test_martins_metrics_for_three_packages():
    metrics = measure(
        {
            "p.web.controller": {"p.core.service", "p.api.port"},
            "p.api.port": {"typing"},
            "p.api.value": set(),
            "p.core.service": {"p.api.port", "p.api.value", "collections", "ambient"},
            "p.core.helper": {"p.api.value"},
        },
        {"p.api.port"},
    )
    assert list(metrics) == ["p.api", "p.core", "p.web"]
    assert_metrics(metrics["p.api"], 3, 0, 0, 0.5, 0.5)
    assert_metrics(metrics["p.core"], 1, 2, 2 / 3, 0, 1 / 3)
    assert_metrics(metrics["p.web"], 0, 2, 1, 0, 0)


def test_an_isolated_package_has_zero_instability():
    assert_metrics(measure({"q.alone.thing": {"json"}}, set())["q.alone"], 0, 0, 0, 0, 1)


def test_each_module_counts_once_however_many_uses_it_has():
    metrics = measure(
        {"r.a.one": {"r.b.x", "r.b.y"}, "r.a.two": {"r.b.x"}, "r.b.x": set(), "r.b.y": set()},
        {"r.b.x", "r.b.y"},
    )
    assert_metrics(metrics["r.a"], 0, 2, 1, 0, 0)
    assert_metrics(metrics["r.b"], 2, 0, 0, 1, 0)
