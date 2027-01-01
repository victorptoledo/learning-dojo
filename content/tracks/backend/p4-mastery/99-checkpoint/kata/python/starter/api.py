"""The HTTP side of the checkout."""

from checkout_saga import CheckoutSaga
from fastapi import FastAPI
from legacy_checkout import LegacyCheckout
from orders import Orders
from problems import add_problem_handlers
from rollout import Rollout


def create_app(
    rollout: Rollout, saga: CheckoutSaga, legacy: LegacyCheckout, orders: Orders
) -> FastAPI:
    app = FastAPI()
    add_problem_handlers(app)
    # TODO: add POST /checkout and GET /orders/{id}.

    return app
