"""Turns every error into an RFC 9457 problem detail."""

import logging
from collections.abc import Sequence
from http import HTTPStatus
from typing import Any

from bank import AccountFrozen, AccountNotFound, InsufficientFunds
from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

TYPES = "https://api.dojo.example/problems/"

_log = logging.getLogger(__name__)


def add_problem_handlers(app: FastAPI) -> None:
    """Makes the app answer every error as `application/problem+json`."""

    @app.exception_handler(AccountNotFound)
    def not_found(request: Request, error: AccountNotFound) -> JSONResponse:
        return _problem(request, 404, "Account not found", str(error), "account-not-found")

    @app.exception_handler(AccountFrozen)
    def frozen(request: Request, error: AccountFrozen) -> JSONResponse:
        return _problem(request, 409, "Account frozen", str(error), "account-frozen")

    @app.exception_handler(InsufficientFunds)
    def insufficient_funds(request: Request, error: InsufficientFunds) -> JSONResponse:
        return _problem(
            request,
            422,
            "Insufficient funds",
            str(error),
            "insufficient-funds",
            balance=error.balance_cents,
            requested=error.requested_cents,
        )

    @app.exception_handler(RequestValidationError)
    def invalid_request(request: Request, error: RequestValidationError) -> JSONResponse:
        found = error.errors()
        if any(item["type"] == "json_invalid" for item in found):
            return _problem(request, 400, "Bad Request", "the body is not valid JSON")
        errors = sorted(
            ({"pointer": _pointer(item["loc"]), "detail": item["msg"]} for item in found),
            key=lambda item: item["pointer"],
        )
        detail = f"the request has {len(errors)} invalid field{'' if len(errors) == 1 else 's'}"
        return _problem(request, 400, "Invalid request", detail, "validation-error", errors=errors)

    @app.exception_handler(StarletteHTTPException)
    def http_error(request: Request, error: StarletteHTTPException) -> JSONResponse:
        """FastAPI's own errors, such as an unknown path."""
        title = HTTPStatus(error.status_code).phrase
        return _problem(request, error.status_code, title, str(error.detail))

    @app.exception_handler(Exception)
    def unexpected(request: Request, error: Exception) -> JSONResponse:
        """Anything else is our bug: log it, and tell the client nothing about our internals."""
        _log.error("unexpected error on %s", request.url.path, exc_info=error)
        return _problem(request, 500, "Internal Server Error", "an unexpected error occurred")


def _pointer(location: Sequence[str | int]) -> str:
    """("body", "amountCents") is "#/amountCents"."""
    return "#/" + "/".join(map(str, location[1:]))


def _problem(
    request: Request, status: int, title: str, detail: str, kind: str = "", **extensions: Any
) -> JSONResponse:
    body = {
        "type": TYPES + kind if kind else "about:blank",
        "title": title,
        "status": status,
        "detail": detail,
        "instance": request.url.path,
        **extensions,
    }
    return JSONResponse(body, status, media_type="application/problem+json")
