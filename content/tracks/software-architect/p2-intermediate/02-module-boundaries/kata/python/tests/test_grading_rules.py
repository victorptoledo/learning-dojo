from fitness.module_rules import violations

MODULES = ["a", "b"]


def test_uses_of_another_modules_api_are_allowed():
    graph = {
        "r.a.internal.service": {"r.b.api", "r.b.api.views", "r.a.internal.table"},
        "r.b.internal.impl": {"r.b.api", "r.b.internal.table"},
    }
    assert violations(graph, "r", MODULES) == []


def test_uses_of_another_modules_internals_are_violations():
    graph = {
        "r.a.internal.service": {"r.b.internal.table", "r.b.facade"},
        "r.b.api": {"r.a.internal.thing"},
    }
    assert violations(graph, "r", MODULES) == [
        "r.a.internal.service -> r.b.facade",
        "r.a.internal.service -> r.b.internal.table",
        "r.b.api -> r.a.internal.thing",
    ]


def test_an_api_must_not_expose_its_own_internals():
    graph = {
        "r.a.api.views": {"r.a.internal.rows", "r.a.api.other"},
        "r.a.internal.rows": {"r.a.api.views"},
    }
    assert violations(graph, "r", MODULES) == ["r.a.api.views -> r.a.internal.rows"]


def test_uses_outside_the_modules_are_not_checked():
    graph = {
        "r.app": {"r.a.internal.service", "r.b.internal.impl"},
        "r.a.internal.service": {"r.app", "dataclasses", "r.shared.money"},
        "r.shared.money": {"r.b.internal.impl"},
    }
    assert violations(graph, "r", MODULES) == []


def test_modules_with_similar_names_are_different_modules():
    graph = {"r.a.internal.service": {"r.ab.internal.thing", "r.b.apix.thing"}}
    assert violations(graph, "r", ["a", "b", "ab"]) == [
        "r.a.internal.service -> r.ab.internal.thing",
        "r.a.internal.service -> r.b.apix.thing",
    ]
