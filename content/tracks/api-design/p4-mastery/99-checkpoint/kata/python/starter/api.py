"""The billing API. Written for you."""

from authentication import tenant_of
from billing import InvoiceStore, PaymentGateway, Tenants
from fastapi import Depends, FastAPI
from invoice_api import invoices_router
from payment_api import payments_router
from problems import add_problem_handlers


def create_app(tenants: Tenants, store: InvoiceStore, gateway: PaymentGateway) -> FastAPI:
    app = FastAPI(dependencies=[Depends(tenant_of)])
    app.state.tenants = tenants
    add_problem_handlers(app)
    app.include_router(invoices_router(store))
    app.include_router(payments_router(store, gateway))
    return app
