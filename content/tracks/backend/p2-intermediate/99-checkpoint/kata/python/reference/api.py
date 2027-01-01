"""POST /orders."""

from fastapi import FastAPI
from order_service import OrderService
from orders import NewOrder
from problems import add_problem_handlers


def create_app(orders: OrderService) -> FastAPI:
    app = FastAPI()
    add_problem_handlers(app)

    @app.post("/orders", status_code=201)
    def place(body: NewOrder) -> dict[str, int]:
        return {"id": orders.place(body).id}

    return app
