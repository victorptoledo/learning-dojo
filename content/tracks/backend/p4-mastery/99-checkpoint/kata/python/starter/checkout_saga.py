"""The new checkout: an orchestrated saga over the inventory, payment and shipping services."""

from models import CheckoutRequest, CheckoutResult
from orders import Orders
from sagas import SagaStore
from services import Inventory, Payments, Shipping


class CheckoutSaga:
    def __init__(
        self,
        orders: Orders,
        sagas: SagaStore,
        inventory: Inventory,
        payments: Payments,
        shipping: Shipping,
    ) -> None:
        self._orders = orders
        self._sagas = sagas
        self._inventory = inventory
        self._payments = payments
        self._shipping = shipping

    def start(self, request: CheckoutRequest) -> CheckoutResult:
        raise NotImplementedError("todo add the order and its saga, and run it")

    def resume(self, saga_id: str) -> CheckoutResult:
        """Runs a saga on from the step it was saved at. A finished one only reports its result."""
        raise NotImplementedError("todo run the saga on")

    def resume_stuck(self) -> int:
        """Resumes every saga that is not finished; a scheduler would call this every minute."""
        raise NotImplementedError("todo resume the sagas that are not finished")
