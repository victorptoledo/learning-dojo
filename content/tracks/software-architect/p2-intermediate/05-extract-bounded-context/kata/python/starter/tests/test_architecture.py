from fitness.import_graph import scan


def uses(user: str, used: str) -> list[str]:
    """The uses in the shop from one package to another."""
    return [
        f"{module} -> {target}"
        for module, targets in scan("shop").items()
        for target in targets
        if f"{module}.".startswith(f"{user}.") and f"{target}.".startswith(f"{used}.")
    ]


def test_structure_no_context_uses_the_legacy_catalog():
    assert uses("shop.sales", "shop.catalog") == []
    assert uses("shop.warehouse", "shop.catalog") == []


def test_structure_the_warehouse_knows_nothing_of_sales():
    assert uses("shop.warehouse", "shop.sales") == []
