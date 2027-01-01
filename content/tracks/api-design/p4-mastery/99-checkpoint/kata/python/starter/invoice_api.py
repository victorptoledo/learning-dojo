"""Invoices, after last month's "cleanup" refactoring."""

from datetime import date, datetime, time, timedelta, timezone
from typing import Self

from authentication import Tenant
from billing import Invoice, InvoiceStore
from fastapi import APIRouter, HTTPException, Response
from pydantic import BaseModel, ConfigDict, Field
from pydantic.alias_generators import to_camel

LISBON = timezone(timedelta(hours=1))


class CamelModel(BaseModel):
    """The names are `due_date` in Python and `dueDate` in JSON."""

    model_config = ConfigDict(alias_generator=to_camel, populate_by_name=True)


class InvoiceView(CamelModel):
    """ "Friendlier" money and dates for the dashboard (merged without review)."""

    id: int
    customer: str
    amount: float
    currency: str
    status: str
    due_date: str
    issued_at: str

    @classmethod
    def of(cls, invoice: Invoice) -> Self:
        return cls(
            id=invoice.id,
            customer=invoice.customer,
            amount=invoice.amount_cents / 100,
            currency=invoice.currency,
            status=invoice.status,
            due_date=datetime.combine(invoice.due_date, time()).isoformat(),
            issued_at=invoice.issued_at.astimezone(LISBON).replace(tzinfo=None).isoformat(),
        )


class NewInvoice(CamelModel):
    customer: str = Field(pattern=r"\S")
    amount: float = Field(gt=0)
    currency: str = Field(pattern="^[A-Z]{3}$")
    due_date: date


def invoices_router(store: InvoiceStore) -> APIRouter:
    router = APIRouter(prefix="/invoices")

    @router.get("")
    def list_invoices(tenant: Tenant) -> dict[str, list[InvoiceView]]:
        return {"data": [InvoiceView.of(invoice) for invoice in store.of_tenant(tenant)]}

    @router.get("/{invoice_id}")
    def get_invoice(invoice_id: int) -> InvoiceView:
        invoice = store.find(invoice_id)
        if invoice is None:
            raise HTTPException(404)
        return InvoiceView.of(invoice)

    @router.post("", status_code=201)
    def create_invoice(request: NewInvoice, response: Response, tenant: Tenant) -> InvoiceView:
        cents = int(request.amount * 100)
        invoice = store.add(tenant, request.customer, cents, request.currency, request.due_date)
        response.headers["Location"] = f"/invoices/{invoice.id}"
        return InvoiceView.of(invoice)

    return router
