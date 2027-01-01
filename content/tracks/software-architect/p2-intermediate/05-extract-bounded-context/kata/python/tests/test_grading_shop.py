import pytest
from shop.app import Shop, create
from shop.catalog.product import Product as LegacyProduct
from shop.sales.documents import Order, Quote
from shop.sales.products import Product, Products
from shop.sales.service import SalesService
from shop.warehouse.service import WarehouseService
from shop.warehouse.stock import StockItem, StockItems


@pytest.fixture
def shop() -> Shop:
    return create(
        [
            LegacyProduct("mug", "Mug", "A mug", 800, False, 350, "A-1", 5),
            LegacyProduct("vase", "Vase", "Old vase", 3000, True, 900, "B-7", 4),
        ]
    )


def test_quotes_and_repricing_stay_in_sales(shop):
    assert shop.sales.quote("mug", 3) == Quote("mug", 3, 2400)
    shop.sales.reprice("mug", 900)
    assert shop.sales.quote("mug", 3) == Quote("mug", 3, 2700)
    assert shop.warehouse.stock("mug") == 5


def test_the_legacy_products_are_split_into_both_contexts(shop):
    assert shop.warehouse.pick_location("mug") == "A-1"
    assert shop.warehouse.pick_location("vase") == "B-7"
    assert shop.warehouse.stock("vase") == 4


def test_an_order_reserves_stock(shop):
    assert shop.sales.place_order("o-1", "mug", 5) == Order("o-1", "mug", 5, 4000)
    assert shop.warehouse.stock("mug") == 0
    with pytest.raises(RuntimeError, match="^out of stock: mug$"):
        shop.sales.place_order("o-2", "mug", 1)


def test_receiving_raises_stock(shop):
    shop.warehouse.receive("mug", 10)
    assert shop.warehouse.stock("mug") == 15
    for sku, quantity in (("mug", 0), ("nope", 1)):
        with pytest.raises(ValueError):
            shop.warehouse.receive(sku, quantity)


def test_bad_orders_touch_no_stock(shop):
    with pytest.raises(RuntimeError, match="^not for sale: vase$"):
        shop.sales.place_order("o-3", "vase", 1)
    for sku, quantity in (("nope", 1), ("mug", 0)):
        with pytest.raises(ValueError):
            shop.sales.place_order("o-4", sku, quantity)
    assert shop.warehouse.stock("vase") == 4
    assert shop.warehouse.stock("mug") == 5


def test_sales_works_with_any_stock():
    asked = []

    class FakeStock:
        def reserve(self, sku: str, quantity: int) -> bool:
            asked.append((sku, quantity))
            return True

    products = Products()
    products.save(Product("pen", "Pen", 150, False))
    sales = SalesService(products, FakeStock())
    assert sales.place_order("o-1", "pen", 4) == Order("o-1", "pen", 4, 600)
    assert asked == [("pen", 4)]


def test_reserve_refuses_without_changing_anything():
    items = StockItems()
    items.save(StockItem("pen", 10, "C-2", 3))
    warehouse = WarehouseService(items)
    assert warehouse.reserve("pen", 4) is False
    assert warehouse.reserve("nope", 1) is False
    assert warehouse.stock("pen") == 3
    assert warehouse.reserve("pen", 3) is True
    assert items.find("pen") == StockItem("pen", 10, "C-2", 0)
