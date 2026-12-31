from fitness.import_graph import scan
from fitness.rules import violations


def test_structure_the_domain_uses_nothing_from_application_or_infra():
    assert violations(scan("shop"), "shop.domain", ["shop.application", "shop.infra"]) == []


def test_a_rule_finds_uses_of_a_subpackage():
    graph = {"a.domain.order": {"a.infra.db.row", "decimal"}, "a.infra.db.row": set()}
    assert violations(graph, "a.domain", ["a.infra"]) == ["a.domain.order -> a.infra.db.row"]
