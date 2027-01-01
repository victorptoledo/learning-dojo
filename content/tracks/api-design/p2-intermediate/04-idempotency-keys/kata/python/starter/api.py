"""POST /payments and POST /refunds, both run through the idempotency layer. Written for you: the
work is in idempotency.py."""

import itertools
from typing import Annotated

from fastapi import FastAPI, Header
from fastapi.responses import JSONResponse
from idempotency import Idempotency
from payments import CardDeclined, Gateway, PaymentRequest, RefundRequest, Reply, Ticker
from problems import add_problem_handlers, problem

Client = Annotated[str, Header(alias="X-Api-Key")]
Key = Annotated[str | None, Header(alias="Idempotency-Key")]


def create_app(gateway: Gateway, ticker: Ticker) -> FastAPI:
    app = FastAPI()
    add_problem_handlers(app)
    idempotency = Idempotency(ticker)
    payment_ids = itertools.count(1)

    @app.post("/payments")
    def pay(request: PaymentRequest, client: Client, key: Key = None) -> JSONResponse:
        def action() -> Reply:
            try:
                charge_id = gateway.charge(request.account, request.amount_cents)
            except CardDeclined as error:
                body = problem(402, "card-declined", "Card declined", str(error))
                return Reply(402, body, {"Content-Type": "application/problem+json"})
            payment_id = f"pay_{next(payment_ids)}"
            body = {"id": payment_id, **request.model_dump(by_alias=True), "chargeId": charge_id}
            return Reply(201, body, {"Location": f"/payments/{payment_id}"})

        return _respond(idempotency.execute(client, key, "POST /payments", request, action))

    @app.post("/refunds")
    def refund(request: RefundRequest, client: Client, key: Key = None) -> JSONResponse:
        def action() -> Reply:
            refund_id = gateway.refund(request.payment_id, request.amount_cents)
            return Reply(201, {"id": refund_id, **request.model_dump(by_alias=True)})

        return _respond(idempotency.execute(client, key, "POST /refunds", request, action))

    return app


def _respond(reply: Reply) -> JSONResponse:
    return JSONResponse(reply.body, reply.status, reply.headers)
