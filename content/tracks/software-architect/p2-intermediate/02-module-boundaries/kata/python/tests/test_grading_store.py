import pytest
from grading_graph import scan
from store.app import Store, create
from store.catalog.api import ProductView
from store.catalog.internal.product_table import ProductRow
from store.orders.api import OrderConfirmation
from store.shipping.api import Shipment

MODULES = ("catalog", "orders", "shipping")
PRODUCTS = [
    ProductRow("pen", "Pen", 150, 20, "S-1"),
    ProductRow("lamp", "Desk lamp", 3500, 1900, "S-2"),
    ProductRow("desk", "Desk", 25_000, 19_000, "S-3"),
]


@pytest.fixture
def store() -> Store:
    return create(PRODUCTS)


def test_structure_the_store_keeps_its_boundaries():
    graph = scan("store")
    assert "store.orders.internal.order_service" in graph, "the scan found no store modules"
    bad = []
    for module, uses in graph.items():
        for used in uses:
            here, there = (f"{name}.".split(".")[1] for name in (module, used))
            if not used.startswith("store.") or {here, there} - set(MODULES):
                continue
            published = f"{used}.".startswith(f"store.{there}.api.")
            leaking = here == there and f"{module}.".startswith(f"store.{here}.api.")
            if not published and (here != there or leaking):
                bad.append(f"{module} -> {used}")
    assert bad == []


def test_the_catalog_publishes_views(store):
    assert store.catalog.product("lamp") == ProductView("lamp", "Desk lamp", 3500, 1900)
    assert store.catalog.product("nope") is None


def test_shipping_works_through_its_api_alone(store):
    ship = store.shipping.ship
    assert ship("x", 2000) == Shipment("x", "letter", 450)
    assert ship("y", 2001) == Shipment("y", "parcel", 900)
    assert ship("z", 20_000) == Shipment("z", "parcel", 900)
    assert ship("w", 20_001) == Shipment("w", "freight", 4000)
    assert len(store.shipping.shipments()) == 4


def test_orders_add_up_goods_and_weight(store):
    confirmation = store.orders.place("o-1", {"pen": 10, "lamp": 1})
    assert confirmation == OrderConfirmation("o-1", 5000, "parcel", 900)
    assert store.shipping.shipments() == [Shipment("o-1", "parcel", 900)]


def test_a_heavy_order_goes_by_freight(store):
    confirmation = store.orders.place("o-2", {"desk": 2})
    assert confirmation == OrderConfirmation("o-2", 50_000, "freight", 4000)


@pytest.mark.parametrize("quantities", [{"pen": 1, "nope": 1}, {"pen": 0}, {"lamp": 1, "pen": -1}])
def test_bad_orders_ship_nothing(store, quantities):
    with pytest.raises(ValueError):
        store.orders.place("o-3", quantities)
    assert store.shipping.shipments() == []
