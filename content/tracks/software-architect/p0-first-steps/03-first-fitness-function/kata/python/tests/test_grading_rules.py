from fitness.rules import violations


def test_a_clean_graph_has_no_violations():
    graph = {"a.domain.order": {"a.domain.line", "decimal"}, "a.infra.table": {"a.domain.order"}}
    assert violations(graph, "a.domain", ["a.infra"]) == []


def test_every_forbidden_use_is_listed_sorted():
    graph = {
        "a.domain.price": {"a.infra.fx", "a.app.checkout"},
        "a.domain.order": {"a.infra.row", "a.domain.line"},
    }
    assert violations(graph, "a.domain", ["a.infra", "a.app"]) == [
        "a.domain.order -> a.infra.row",
        "a.domain.price -> a.app.checkout",
        "a.domain.price -> a.infra.fx",
    ]


def test_overlapping_forbidden_packages_list_a_use_once():
    graph = {"a.domain.order": {"a.infra.db.row"}}
    assert violations(graph, "a.domain", ["a.infra", "a.infra.db"]) == [
        "a.domain.order -> a.infra.db.row"
    ]


def test_subpackages_and_the_packages_themselves_count():
    graph = {"a.domain.pricing.tax": {"a.infra.http.client"}, "a.domain": {"a.infra"}}
    assert violations(graph, "a.domain", ["a.infra"]) == [
        "a.domain -> a.infra",
        "a.domain.pricing.tax -> a.infra.http.client",
    ]


def test_a_package_with_a_longer_name_is_not_a_subpackage():
    graph = {"a.domain.order": {"a.infrastructure.row"}, "a.domainx.thing": {"a.infra.row"}}
    assert violations(graph, "a.domain", ["a.infra"]) == []


def test_modules_outside_the_ruled_package_may_use_anything():
    graph = {"a.app": {"a.infra.row", "a.domain.order"}, "a.infra.row": {"a.domain.order"}}
    assert violations(graph, "a.domain", ["a.infra"]) == []
