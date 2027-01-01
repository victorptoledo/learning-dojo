"""Problem details for every error. Written for you."""

from http import HTTPStatus

from errors import StatementsError
from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from rate_provider import UnknownCurrencyError


def add_problem_handlers(app: FastAPI) -> None:
    def problem(status: int, detail: str, headers: dict[str, str] | None = None) -> JSONResponse:
        body = {"title": HTTPStatus(status).phrase, "status": status, "detail": detail}
        return JSONResponse(body, status, headers, media_type="application/problem+json")

    @app.exception_handler(StatementsError)
    def refused(request: Request, error: StatementsError) -> JSONResponse:
        seconds = error.retry_after and f"{error.retry_after.total_seconds():.0f}"
        return problem(error.status, str(error), {"Retry-After": seconds} if seconds else None)

    @app.exception_handler(UnknownCurrencyError)
    def unknown_currency(request: Request, error: UnknownCurrencyError) -> JSONResponse:
        return problem(400, str(error))

    @app.exception_handler(RequestValidationError)
    def invalid(request: Request, error: RequestValidationError) -> JSONResponse:
        return problem(400, str(error.errors()[0]["msg"]))
