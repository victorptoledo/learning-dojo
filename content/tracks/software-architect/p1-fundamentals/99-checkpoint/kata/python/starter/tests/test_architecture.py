from fitness.hexagonal_rules import violations
from fitness.import_graph import scan


def test_structure_the_library_keeps_the_dependency_rule():
    assert violations(scan("library"), "library") == []
