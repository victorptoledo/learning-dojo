"""The HTTP side of the API."""

from account_service import AccountService
from fastapi import FastAPI
from models import SloReport
from problems import add_problem_handlers
from slo import SloTracker


def create_app(accounts: AccountService, slo: SloTracker) -> FastAPI:
    app = FastAPI()
    add_problem_handlers(app)
    # TODO: add a middleware that records the requests to /accounts, and the four endpoints.

    @app.get("/slo")
    def report() -> SloReport:
        return slo.report()

    return app
