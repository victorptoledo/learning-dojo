from store.app import create
from store.catalog.internal.product_table import ProductRow
from store.orders.api import OrderConfirmation


def test_a_light_order_goes_as_a_letter():
    store = create([ProductRow("pen", "Pen", 150, 20, "S-1")])
    assert store.orders.place("o-1", {"pen": 3}) == OrderConfirmation("o-1", 450, "letter", 450)
