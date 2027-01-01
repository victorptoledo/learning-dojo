"""The HTTP side of the API."""

from collections.abc import Awaitable, Callable
from typing import Annotated

from account_service import AccountService
from caller import User
from fastapi import FastAPI, Query, Request, Response
from models import AccountUpdate, AccountView, BalanceView, EntryView, SloReport
from problems import add_problem_handlers
from slo import SloTracker


def create_app(accounts: AccountService, slo: SloTracker) -> FastAPI:
    app = FastAPI()
    add_problem_handlers(app)

    @app.middleware("http")
    async def measure(
        request: Request, call_next: Callable[[Request], Awaitable[Response]]
    ) -> Response:
        if not request.url.path.startswith("/accounts"):
            return await call_next(request)
        good = False
        try:
            response = await call_next(request)
            good = response.status_code < 500
            return response
        finally:
            slo.record(good)

    @app.get("/accounts/{account_id}")
    def get(user: User, account_id: int) -> AccountView:
        return accounts.get(user, account_id)

    @app.patch("/accounts/{account_id}")
    def rename(user: User, account_id: int, update: AccountUpdate) -> AccountView:
        return accounts.rename(user, account_id, update)

    @app.get("/accounts/{account_id}/entries")
    def entries(
        user: User,
        account_id: int,
        q: str | None = None,
        sort: str = "-bookedOn",
        size: Annotated[int, Query(ge=1, le=100)] = 20,
    ) -> list[EntryView]:
        return accounts.entries(user, account_id, q, sort, size)

    @app.get("/accounts/{account_id}/balance")
    def balance(
        user: User, account_id: int, currency: Annotated[str, Query(alias="in")]
    ) -> BalanceView:
        return accounts.balance(user, account_id, currency)

    @app.get("/slo")
    def report() -> SloReport:
        return slo.report()

    return app
