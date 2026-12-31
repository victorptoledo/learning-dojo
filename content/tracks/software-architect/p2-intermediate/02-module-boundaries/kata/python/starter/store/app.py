"""The composition root: it may know every module's internals, nothing else may."""

from collections.abc import Iterable
from dataclasses import dataclass

from store.catalog.api import Catalog
from store.catalog.internal.catalog_service import CatalogService
from store.catalog.internal.product_table import ProductRow, ProductTable
from store.orders.api import Orders
from store.orders.internal.order_service import OrderService
from store.orders.internal.order_store import OrderStore
from store.shipping.api import Shipping
from store.shipping.internal.shipping_service import ShippingService


@dataclass(frozen=True)
class Store:
    """The wired store, as other code sees it: three apis. Do not change it."""

    catalog: Catalog
    orders: Orders
    shipping: Shipping


def create(products: Iterable[ProductRow]) -> Store:
    table, order_store = ProductTable(products), OrderStore()
    shipping = ShippingService(order_store)
    return Store(CatalogService(table), OrderService(table, order_store, shipping), shipping)
