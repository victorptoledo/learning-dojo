from dataclasses import fields

from grading_graph import scan
from shop.sales.products import Product
from shop.warehouse.stock import StockItem


def uses(user: str, *forbidden: str) -> list[str]:
    graph = scan("shop")
    assert "shop.sales.service" in graph, "the scan found no shop modules"
    return [
        f"{module} -> {target}"
        for module, targets in graph.items()
        for target in targets
        if module.startswith(user)
        and target.startswith(forbidden)
        and not f"{target}.".startswith("shop.warehouse.api.")
    ]


def test_structure_sales_uses_only_the_warehouse_api():
    assert uses("shop.sales", "shop.catalog", "shop.warehouse") == []


def test_structure_the_warehouse_uses_neither_sales_nor_the_legacy_catalog():
    assert uses("shop.warehouse", "shop.catalog", "shop.sales") == []


def test_each_context_has_its_own_model():
    assert [f.name for f in fields(Product)] == ["sku", "name", "price_cents", "discontinued"]
    assert [f.name for f in fields(StockItem)] == ["sku", "weight_grams", "bin", "on_hand"]
