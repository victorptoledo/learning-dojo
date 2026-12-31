from shop.app import create
from shop.catalog.product import Product
from shop.sales.documents import Order


def test_an_order_takes_stock_from_the_warehouse():
    shop = create([Product("mug", "Mug", "A mug", 800, False, 350, "A-1", 5)])
    assert shop.sales.place_order("o-1", "mug", 2) == Order("o-1", "mug", 2, 1600)
    assert shop.warehouse.stock("mug") == 3
