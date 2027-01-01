"""Paying an invoice, safe to retry: one charge per invoice, whatever the network does."""

import itertools
import threading
from dataclasses import replace
from typing import Annotated

from authentication import Tenant
from billing import PAID, Invoice, InvoiceStore, PaymentGateway
from errors import AlreadyPaid, AmountMismatch, KeyMissing, KeyReused
from fastapi import APIRouter, Header, Response
from invoice_api import CamelModel, owned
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

    lock = threading.Lock()
    by_key: dict[tuple[str, str], Payment] = {}

    @router.post("", status_code=201)
    def pay(
        invoice_id: int,
        request: PaymentRequest,
        response: Response,
        tenant: Tenant,
        key: Annotated[str | None, Header(alias="Idempotency-Key")] = None,
    ) -> Payment:
        if key is None or not key.strip():
            raise KeyMissing
        with lock:
            payment = by_key.get((tenant, key))
            if payment is None:
                # This may raise, and then the key stays free.
                payment = charge(owned(store, tenant, invoice_id), request.amount_cents)
                by_key[tenant, key] = payment
            elif (payment.invoice_id, payment.amount_cents) != (invoice_id, request.amount_cents):
                raise KeyReused
            else:
                response.headers["Idempotent-Replayed"] = "true"
        response.headers["Location"] = f"/invoices/{invoice_id}/payments/{payment.id}"
        return payment

    def charge(invoice: Invoice, amount_cents: int) -> Payment:
        if invoice.status == PAID:
            raise AlreadyPaid(invoice.id)
        if amount_cents != invoice.amount_cents:
            raise AmountMismatch(invoice.amount_cents)
        charge_id = gateway.charge(invoice.tenant, invoice.id, amount_cents)
        store.save(replace(invoice, status=PAID))
        return Payment(
            id=f"pay_{next(ids)}",
            invoice_id=invoice.id,
            amount_cents=amount_cents,
            currency=invoice.currency,
            charge_id=charge_id,
        )

    return router
