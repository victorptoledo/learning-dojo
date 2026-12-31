from collections.abc import Mapping

from store.catalog.internal.product_table import ProductTable
from store.orders.api import OrderConfirmation
from store.orders.internal.order_store import OrderStore
from store.shipping.internal.shipping_service import ShippingService


class OrderService:
    """Places orders."""

    def __init__(
        self, products: ProductTable, store: OrderStore, shipping: ShippingService
    ) -> None:
        self._products = products
        self._store = store
        self._shipping = shipping

    def place(self, order_id: str, quantities: Mapping[str, int]) -> OrderConfirmation:
        goods = weight = 0
        for sku, quantity in quantities.items():
            product = self._products.find(sku)
            if product is None:
                raise ValueError(f"unknown sku {sku}")
            if quantity <= 0:
                raise ValueError(f"bad quantity for {sku}")
            goods += product.price_cents * quantity
            weight += product.weight_grams * quantity
        self._store.record(order_id, weight)
        shipment = self._shipping.ship(order_id)
        return OrderConfirmation(order_id, goods, shipment.carrier, shipment.cost_cents)
