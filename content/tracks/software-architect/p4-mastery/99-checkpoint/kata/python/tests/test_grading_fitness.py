from pathlib import Path

import grading_graph
from fitness.architecture_rules import violations

SHOP = grading_graph.scan("shop")
ENGINES = ("legacy", "shop.pricing.legacy", "shop.pricing.modern")


def uses(module: str, *forbidden: str) -> list[str]:
    """What a module of the real shop imports from these packages."""
    assert module in SHOP, f"the shop has no module {module}"
    return [t for t in sorted(SHOP[module]) for f in forbidden if t == f or t.startswith(f + ".")]


def test_the_checkout_knows_only_the_pricing_port():
    forbidden = (*ENGINES, "shop.pricing.strangler")
    assert uses("shop.checkout", *forbidden) == []
    assert uses("shop.checkout", "shop.pricing.api") == ["shop.pricing.api"]


def test_the_modern_pricing_knows_neither_the_legacy_nor_the_strangler():
    forbidden = ("legacy", "shop.pricing.legacy", "shop.pricing.strangler")
    assert uses("shop.pricing.modern", *forbidden) == []


def test_the_strangler_and_the_port_do_not_know_the_engines():
    assert uses("shop.pricing.strangler", *ENGINES) == []
    assert uses("shop.pricing.api", *ENGINES) == []


def test_the_legacy_rule_allows_only_the_adapter_and_the_root():
    graph = {
        "shop.reports.monthly": {"legacy.price_engine", "legacy.codes"},
        "shop.pricing.legacy": {"legacy.price_engine", "typing"},
        "shop.pricing.legacy.codes": {"legacy.codes"},
        "shop.pricing.legacy_tools": {"legacy.price_engine"},
        "shop.app": {"legacy.price_engine"},
        "shop.application": {"legacy.price_engine"},
        "shop.cart": {"legacy_reports.monthly"},
    }
    assert list(violations(graph)) == [
        "legacy: shop.application -> legacy.price_engine",
        "legacy: shop.pricing.legacy_tools -> legacy.price_engine",
        "legacy: shop.reports.monthly -> legacy.codes",
        "legacy: shop.reports.monthly -> legacy.price_engine",
    ]


def test_the_modern_rule_keeps_the_new_code_clean():
    graph = {
        "shop.pricing.modern.rules": {"shop.pricing.strangler"},
        "shop.pricing.modern": {"shop.pricing.legacy", "shop.pricing.api"},
        "shop.pricing.strangler": {"shop.pricing.api"},
    }
    assert list(violations(graph)) == [
        "modern: shop.pricing.modern -> shop.pricing.legacy",
        "modern: shop.pricing.modern.rules -> shop.pricing.strangler",
    ]


def test_the_api_rule_keeps_callers_on_the_port():
    graph = {
        "shop.orders.basket": {"shop.pricing.strangler"},
        "shop.checkout": {"shop.pricing.api", "shop.pricing.modern"},
        "shop.pricing.strangler": {"shop.pricing.api"},
        "shop.app": {"shop.pricing.modern"},
    }
    assert list(violations(graph)) == [
        "api: shop.checkout -> shop.pricing.modern",
        "api: shop.orders.basket -> shop.pricing.strangler",
    ]


def test_a_clean_graph_has_no_violations():
    assert list(violations({"shop.checkout": {"shop.pricing.api", "dataclasses"}})) == []


def test_the_baseline_matches_the_shop_exactly():
    text = Path(__file__).parent.parent.joinpath("fitness-baseline.txt").read_text()
    baseline = sorted(line.strip() for line in text.splitlines() if line.strip())
    assert baseline == ["legacy: shop.reports -> legacy.price_engine"]
    assert list(violations(SHOP)) == baseline
