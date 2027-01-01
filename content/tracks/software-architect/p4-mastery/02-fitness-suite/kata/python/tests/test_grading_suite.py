import grading_graph
from fitness.suite import violations


def test_the_suite_reports_cycles_and_packages_far_from_the_main_sequence():
    graph = {
        "s.d.user": {"s.c.base", "s.c.rule"},
        "s.a.one": {"s.b.two"},
        "s.b.two": {"s.a.one"},
        "s.c.base": set(),
        "s.c.rule": set(),
    }
    assert list(violations(graph, set())) == ["cycle: s.a, s.b", "main sequence: s.c D=1.00"]


def test_only_distances_above_the_limit_are_reported():
    graph = {name: set() for name in ("t.a.a1", "t.a.c1", "t.a.c2", "t.a.c3", "t.b.a1", "t.b.c1")}
    assert list(violations(graph, {"t.a.a1", "t.b.a1"})) == ["main sequence: t.a D=0.75"]


def test_the_real_app_matches_its_baseline():
    found = violations(grading_graph.scan("app"), grading_graph.abstract_modules("app"))
    assert list(found) == ["cycle: app.store, app.web"]
