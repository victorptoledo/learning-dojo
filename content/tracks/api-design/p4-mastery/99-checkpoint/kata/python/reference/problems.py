"""Problem details (RFC 9457): precise for the client's mistakes, silent about our own."""

import logging
import uuid
from collections.abc import Mapping
from typing import Any

from authentication import Unauthorized
from billing import GatewayUnavailable
from errors import (
    AlreadyPaid,
    AmountMismatch,
    InvalidCursor,
    InvalidParameter,
    InvoiceNotFound,
    KeyMissing,
    KeyReused,
)
from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

TYPES = "https://api.dojo.example/problems/"
PROBLEMS: dict[type[Exception], tuple[int, str, str]] = {
    InvalidParameter: (400, "invalid-parameter", "Invalid parameter"),
    InvalidCursor: (400, "invalid-cursor", "Invalid cursor"),
    InvoiceNotFound: (404, "invoice-not-found", "Invoice not found"),
    KeyMissing: (400, "idempotency-key-missing", "Idempotency key missing"),
    KeyReused: (422, "idempotency-key-reused", "Idempotency key reused"),
    AlreadyPaid: (409, "invoice-already-paid", "Invoice already paid"),
    AmountMismatch: (422, "amount-mismatch", "Amount mismatch"),
}

logger = logging.getLogger(__name__)


def problem(
    status: int,
    kind: str,
    title: str,
    detail: str,
    headers: Mapping[str, str] | None = None,
    **extra: Any,
) -> JSONResponse:
    body = {"type": TYPES + kind, "title": title, "status": status, "detail": detail, **extra}
    return JSONResponse(body, status, headers, media_type="application/problem+json")


def add_problem_handlers(app: FastAPI) -> None:
    @app.exception_handler(Unauthorized)
    def unauthorized(request: Request, error: Unauthorized) -> JSONResponse:
        """Written for you, and correct: keep it."""
        detail = "a valid API key is required: Authorization: Bearer <key>"
        challenge = {"WWW-Authenticate": 'Bearer error="invalid_token"'}
        return problem(401, "unauthorized", "Unauthorized", detail, challenge)

    @app.exception_handler(RequestValidationError)
    def invalid(request: Request, error: RequestValidationError) -> JSONResponse:
        """Written for you, and correct: keep it."""
        first = error.errors()[0]
        field = ".".join(str(part) for part in first["loc"])
        return problem(400, "invalid-request", "Invalid request", f"{field}: {first['msg']}")

    def client_mistake(request: Request, error: Exception) -> JSONResponse:
        return problem(*PROBLEMS[type(error)], str(error))

    for error in PROBLEMS:
        app.add_exception_handler(error, client_mistake)

    @app.exception_handler(GatewayUnavailable)
    def provider_down(request: Request, error: GatewayUnavailable) -> JSONResponse:
        title = "Payment provider unavailable"
        detail = "the provider is not answering; nothing was charged, retry later with the same key"
        return problem(503, "payment-provider-unavailable", title, detail, {"Retry-After": "30"})

    @app.exception_handler(Exception)
    def unexpected(request: Request, error: Exception) -> JSONResponse:
        """Our own bugs: log everything, tell the client nothing but an id to quote."""
        incident = f"urn:uuid:{uuid.uuid4()}"
        logger.error("unexpected error %s", incident, exc_info=error)
        detail = "something went wrong on our side; quote the instance if you contact support"
        return problem(500, "internal-error", "Internal Server Error", detail, instance=incident)
