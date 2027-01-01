from fitness.import_graph import scan
from fitness.module_rules import violations


def test_structure_modules_talk_only_through_their_apis():
    assert violations(scan("store"), "store", ["catalog", "orders", "shipping"]) == []
