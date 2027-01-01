from fitness.import_graph import package_dependencies, scan


def test_structure_billing_does_not_use_orders():
    packages = package_dependencies(scan("shop"))
    print(packages)
    assert "shop.orders" not in packages["shop.billing"], "billing still uses orders"
