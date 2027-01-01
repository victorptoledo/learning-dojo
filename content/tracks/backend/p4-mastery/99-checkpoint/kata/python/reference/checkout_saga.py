"""The new checkout: an orchestrated saga over the inventory, payment and shipping services."""

from models import CheckoutRequest, CheckoutResult, OrderStatus
from orders import Orders
from sagas import Saga, SagaStep, SagaStore
from services import Inventory, Payments, Shipping, StepFailed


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
        name = request.customer_name
        order_id = self._orders.add(request, name, name, OrderStatus.PENDING)
        saga = Saga(order_id, request)
        self._sagas.save(saga)
        return self._run(saga)

    def resume(self, saga_id: str) -> CheckoutResult:
        """Runs a saga on from the step it was saved at. A finished one only reports its result."""
        return self._run(self._sagas.get(saga_id))

    def resume_stuck(self) -> int:
        """Resumes every saga that is not finished; a scheduler would call this every minute."""
        stuck = [saga for saga in self._sagas.all() if not saga.step.finished]
        for saga in stuck:
            self._run(saga)
        return len(stuck)

    def _run(self, saga: Saga) -> CheckoutResult:
        # Each save stands on its own, so a crash leaves the last saved step.
        while not saga.step.finished:
            try:
                saga = saga.move_to(self._run_step(saga))
            except StepFailed as refusal:
                saga = saga.fail(str(refusal))
            self._sagas.save(saga)
        order = self._orders.find(saga.order_id)
        assert order is not None
        return CheckoutResult(
            order_id=order.id, status=order.status, reason=order.reason, path="saga"
        )

    def _run_step(self, saga: Saga) -> SagaStep:
        """Runs the current step and gives the next one."""
        match saga.step:
            case SagaStep.RESERVING:
                self._inventory.reserve(saga.id, saga.request.sku, saga.request.quantity)
                return SagaStep.CHARGING
            # ... one case for each of the other steps
            case SagaStep.CHARGING:
                self._payments.charge(saga.id, saga.request.total_cents)
                return SagaStep.SHIPPING
            case SagaStep.SHIPPING:
                self._shipping.schedule(saga.id, saga.request.address)
                self._orders.set_status(saga.order_id, OrderStatus.CONFIRMED)
                return SagaStep.DONE
            case _:
                self._compensate(saga)
                return SagaStep.COMPENSATED

    def _compensate(self, saga: Saga) -> None:
        """Undoes, newest first, the steps before the one that failed. Safe to run again."""
        if saga.failed_at is SagaStep.SHIPPING:
            self._payments.refund(saga.id)
        if saga.failed_at in (SagaStep.SHIPPING, SagaStep.CHARGING):
            self._inventory.release(saga.id)
        self._orders.set_status(saga.order_id, OrderStatus.CANCELLED, saga.reason)
