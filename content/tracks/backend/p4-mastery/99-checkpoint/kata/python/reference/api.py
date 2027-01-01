"""The HTTP side of the checkout."""

from typing import Annotated

from checkout_saga import CheckoutSaga
from fastapi import FastAPI, Header, HTTPException, Response
from flags import SAGA_CHECKOUT
from legacy_checkout import LegacyCheckout
from models import CheckoutRequest, CheckoutResult, OrderStatus, OrderView
from orders import Orders
from problems import add_problem_handlers
from rollout import Rollout


def create_app(
    rollout: Rollout, saga: CheckoutSaga, legacy: LegacyCheckout, orders: Orders
) -> FastAPI:
    app = FastAPI()
    add_problem_handlers(app)

    @app.post("/checkout", status_code=201)
    def checkout(
        request: CheckoutRequest, x_user: Annotated[str, Header()], response: Response
    ) -> CheckoutResult:
        if rollout.enabled(SAGA_CHECKOUT, x_user):
            result = saga.start(request)
        else:
            result = legacy.checkout(request)
        if result.status is not OrderStatus.CONFIRMED:
            response.status_code = 422
        return result

    @app.get("/orders/{order_id}")
    def order(order_id: int) -> OrderView:
        found = orders.find(order_id)
        if found is None:
            raise HTTPException(404, "order not found")
        # The backfill has not reached the rows without a customer yet.
        customer = found.customer_name if found.customer is None else found.customer
        return OrderView(id=found.id, customer=customer, status=found.status, reason=found.reason)

    return app
