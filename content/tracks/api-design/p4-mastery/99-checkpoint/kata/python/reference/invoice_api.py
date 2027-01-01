"""Invoices: the v1 contract restored, each tenant's own invoices only, in bounded pages."""

import base64
import re
from datetime import date, datetime

from authentication import Tenant
from billing import Invoice, InvoiceStore
from errors import InvalidCursor, InvalidParameter, InvoiceNotFound
from fastapi import APIRouter, Request, Response
from pydantic import BaseModel, ConfigDict, Field
from pydantic.alias_generators import to_camel

DEFAULT_LIMIT = 50
MAX_LIMIT = 200


class CamelModel(BaseModel):
    """The names are `due_date` in Python and `dueDate` in JSON."""

    model_config = ConfigDict(alias_generator=to_camel, populate_by_name=True, from_attributes=True)


class InvoiceView(CamelModel):
    """The wire format of version 1: money in cents, a calendar day, an instant in UTC."""

    id: int
    customer: str
    amount_cents: int
    currency: str
    status: str
    due_date: date
    issued_at: datetime


class NewInvoice(CamelModel):
    customer: str = Field(pattern=r"\S")
    amount_cents: int = Field(gt=0, strict=True)
    currency: str = Field(pattern="^[A-Z]{3}$")
    due_date: date


class Page(CamelModel):
    data: list[InvoiceView]
    next_cursor: str | None


def invoices_router(store: InvoiceStore) -> APIRouter:
    router = APIRouter(prefix="/invoices")

    @router.get("")
    def list_invoices(
        request: Request,
        response: Response,
        tenant: Tenant,
        limit: int = DEFAULT_LIMIT,
        cursor: str | None = None,
    ) -> Page:
        if not 1 <= limit <= MAX_LIMIT:
            raise InvalidParameter(f"limit must be between 1 and {MAX_LIMIT}")
        after_id = 0 if cursor is None else decode(cursor)
        found = store.of_tenant_after(tenant, after_id, limit + 1)
        page = [InvoiceView.model_validate(invoice) for invoice in found[:limit]]
        if len(found) <= limit:
            return Page(data=page, next_cursor=None)
        following = encode(page[-1].id)
        url = request.url.include_query_params(cursor=following)
        response.headers["Link"] = f'<{url}>; rel="next"'
        return Page(data=page, next_cursor=following)

    @router.get("/{invoice_id}")
    def get_invoice(invoice_id: int, tenant: Tenant) -> InvoiceView:
        return InvoiceView.model_validate(owned(store, tenant, invoice_id))

    @router.post("", status_code=201)
    def create_invoice(request: NewInvoice, response: Response, tenant: Tenant) -> InvoiceView:
        invoice = store.add(
            tenant, request.customer, request.amount_cents, request.currency, request.due_date
        )
        response.headers["Location"] = f"/invoices/{invoice.id}"
        return InvoiceView.model_validate(invoice)

    return router


def owned(store: InvoiceStore, tenant: str, invoice_id: int) -> Invoice:
    """The tenant's own invoice; another tenant's is as unknown as one that does not exist."""
    invoice = store.find(invoice_id)
    if invoice is None or invoice.tenant != tenant:
        raise InvoiceNotFound(invoice_id)
    return invoice


def encode(last_id: int) -> str:
    return base64.urlsafe_b64encode(f"v1:{last_id}".encode()).decode().rstrip("=")


def decode(cursor: str) -> int:
    try:
        text = base64.urlsafe_b64decode(cursor + "==").decode("ascii")
    except ValueError:
        raise InvalidCursor from None
    if (match := re.fullmatch(r"v1:(\d+)", text)) is None:
        raise InvalidCursor
    return int(match[1])
