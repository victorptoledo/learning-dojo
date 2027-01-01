"""POST /payments."""

from fastapi import FastAPI
from payment_service import PaymentService
from problems import add_problem_handlers


def create_app(payments: PaymentService) -> FastAPI:
    app = FastAPI()
    add_problem_handlers(app)
    # TODO: add POST /payments.

    return app
