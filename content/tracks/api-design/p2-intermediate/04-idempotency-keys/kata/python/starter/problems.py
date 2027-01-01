"""Problem details for the errors. Written for you."""

from typing import Any

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from payments import GatewayUnavailable, KeyMissing, KeyReused, RequestInProgress

TYPES = "https://api.dojo.example/problems/"
PROBLEMS: dict[type[Exception], tuple[int, str, str, dict[str, str]]] = {
    KeyMissing: (400, "idempotency-key-missing", "Idempotency key missing", {}),
    KeyReused: (422, "idempotency-key-reused", "Idempotency key reused", {}),
    # The client should send the same request again a moment later.
    RequestInProgress: (409, "request-in-progress", "Request in progress", {"Retry-After": "1"}),
    # Safe to retry with the same key.
    GatewayUnavailable: (
        503,
        "gateway-unavailable",
        "Payment gateway unavailable",
        {"Retry-After": "2"},
    ),
}


def problem(status: int, kind: str, title: str, detail: str) -> dict[str, Any]:
    return {"type": TYPES + kind, "title": title, "status": status, "detail": detail}


def add_problem_handlers(app: FastAPI) -> None:
    def handle(request: Request, error: Exception) -> JSONResponse:
        status, kind, title, headers = PROBLEMS[type(error)]
        body = problem(status, kind, title, str(error)) | {"instance": request.url.path}
        return JSONResponse(body, status, headers, media_type="application/problem+json")

    for error in PROBLEMS:
        app.add_exception_handler(error, handle)

    @app.exception_handler(RequestValidationError)
    def invalid(request: Request, error: RequestValidationError) -> JSONResponse:
        body = problem(400, "validation-error", "Invalid request", str(error.errors()[0]["msg"]))
        return JSONResponse(body, 400, media_type="application/problem+json")
