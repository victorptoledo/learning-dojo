"""POST /payments."""

from typing import Annotated

from fastapi import FastAPI, Header, Response
from payment_service import PaymentService
from payments import Payment, PaymentRequest
from problems import add_problem_handlers


def create_app(payments: PaymentService) -> FastAPI:
    app = FastAPI()
    add_problem_handlers(app)

    @app.post("/payments", status_code=201)
    def pay(
        body: PaymentRequest,
        response: Response,
        idempotency_key: Annotated[str, Header(pattern=r"\S")],
    ) -> Payment:
        outcome = payments.pay(idempotency_key.strip(), body)
        response.headers["Location"] = f"/payments/{outcome.payment.id}"
        response.headers["Idempotent-Replayed"] = str(outcome.replayed).lower()
        return outcome.payment

    return app
