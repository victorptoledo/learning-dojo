"""The composition root."""

from collections.abc import Iterable
from dataclasses import dataclass

from shop.catalog.product import Product as LegacyProduct
from shop.sales.products import Product, Products
from shop.sales.service import SalesService
from shop.warehouse.service import WarehouseService
from shop.warehouse.stock import StockItem, StockItems


@dataclass(frozen=True)
class Shop:
    """The wired shop. Do not change it."""

    sales: SalesService
    warehouse: WarehouseService


def create(legacy: Iterable[LegacyProduct]) -> Shop:
    products, items = Products(), StockItems()
    for old in legacy:
        products.save(Product(old.sku, old.name, old.price_cents, old.discontinued))
        items.save(StockItem(old.sku, old.weight_grams, old.bin_location, old.stock_on_hand))
    warehouse = WarehouseService(items)
    return Shop(SalesService(products, warehouse), warehouse)
