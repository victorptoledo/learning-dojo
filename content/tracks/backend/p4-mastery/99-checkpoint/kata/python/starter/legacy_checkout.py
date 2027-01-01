"""The checkout of the monolith."""

from models import CheckoutRequest, CheckoutResult, OrderStatus
from orders import Orders


class LegacyCheckout:
    """Still serves the users outside the rollout. In the real monolith, stock and payments were local
    tables in this same transaction; here it simply confirms the order."""

    def __init__(self, orders: Orders) -> None:
        self._orders = orders

    def checkout(self, request: CheckoutRequest) -> CheckoutResult:
        # TODO: this writer knows only the old column.
        order_id = self._orders.add(request, request.customer_name, None, OrderStatus.CONFIRMED)
        return CheckoutResult(
            order_id=order_id, status=OrderStatus.CONFIRMED, reason=None, path="legacy"
        )
