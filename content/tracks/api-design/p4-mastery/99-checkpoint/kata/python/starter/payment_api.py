"""Paying an invoice. The mobile app retries this call when the network is slow."""

import itertools
from dataclasses import replace

from billing import PAID, InvoiceStore, PaymentGateway
from fastapi import APIRouter, HTTPException, Response
from invoice_api import CamelModel
from pydantic import Field


class PaymentRequest(CamelModel):
    amount_cents: int = Field(strict=True)


class Payment(CamelModel):
    id: str
    invoice_id: int
    amount_cents: int
    currency: str
    charge_id: str


def payments_router(store: InvoiceStore, gateway: PaymentGateway) -> APIRouter:
    router = APIRouter(prefix="/invoices/{invoice_id}/payments")
    ids = itertools.count(1)

    @router.post("", status_code=201)
    def pay(invoice_id: int, request: PaymentRequest, response: Response) -> Payment:
        invoice = store.find(invoice_id)
        if invoice is None:
            raise HTTPException(404)
        charge_id = gateway.charge(invoice.tenant, invoice.id, request.amount_cents)
        store.save(replace(invoice, status=PAID))
        payment = Payment(
            id=f"pay_{next(ids)}",
            invoice_id=invoice.id,
            amount_cents=request.amount_cents,
            currency=invoice.currency,
            charge_id=charge_id,
        )
        response.headers["Location"] = f"/invoices/{invoice_id}/payments/{payment.id}"
        return payment

    return router
