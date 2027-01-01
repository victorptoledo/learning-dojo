"""POST /orders."""

from fastapi import FastAPI
from order_service import OrderService
from problems import add_problem_handlers


def create_app(orders: OrderService) -> FastAPI:
    app = FastAPI()
    add_problem_handlers(app)
    # TODO: add POST /orders.

    return app
