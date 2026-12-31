from collections.abc import Mapping

from store.catalog.api import Catalog
from store.orders.api import OrderConfirmation
from store.shipping.api import Shipping


class OrderService:
    """Places orders."""

    def __init__(self, catalog: Catalog, shipping: Shipping) -> None:
        self._catalog = catalog
        self._shipping = shipping

    def place(self, order_id: str, quantities: Mapping[str, int]) -> OrderConfirmation:
        goods = weight = 0
        for sku, quantity in quantities.items():
            product = self._catalog.product(sku)
            if product is None:
                raise ValueError(f"unknown sku {sku}")
            if quantity <= 0:
                raise ValueError(f"bad quantity for {sku}")
            goods += product.price_cents * quantity
            weight += product.weight_grams * quantity
        shipment = self._shipping.ship(order_id, weight)
        return OrderConfirmation(order_id, goods, shipment.carrier, shipment.cost_cents)
