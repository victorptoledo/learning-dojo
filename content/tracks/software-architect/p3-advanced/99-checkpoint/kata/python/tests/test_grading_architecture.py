from graphlib import TopologicalSorter

from grading_graph import package_dependencies, scan


def packages_used_by(*packages: str) -> set[str]:
    """The packages of the app that these packages use, themselves excluded."""
    graph = scan("travel")
    assert "travel.domain.trip" in graph, "the scan found no travel modules"
    found = set()
    for module, uses in graph.items():
        here = ".".join(module.split(".")[:2])
        if here in packages:
            found |= {".".join(used.split(".")[:2]) for used in uses if used.startswith("travel")}
    return found - set(packages)


def test_structure_the_domain_uses_nothing_else_of_the_app():
    assert packages_used_by("travel.domain") == set()


def test_structure_the_messages_know_only_the_domain():
    assert packages_used_by("travel.messaging") <= {"travel.domain"}


def test_structure_only_the_composition_root_knows_the_adapters():
    others = packages_used_by("travel.domain", "travel.messaging", "travel.application")
    assert "travel.adapters" not in others


def test_structure_the_packages_have_no_cycle():
    TopologicalSorter(package_dependencies(scan("travel"))).prepare()
