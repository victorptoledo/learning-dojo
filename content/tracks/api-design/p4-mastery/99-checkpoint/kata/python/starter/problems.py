"""Problem details (RFC 9457) for the errors of the billing API."""

import traceback
from collections.abc import Mapping
from typing import Any

from authentication import Unauthorized
from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

TYPES = "https://api.dojo.example/problems/"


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

    @app.exception_handler(Exception)
    def anything(request: Request, error: Exception) -> JSONResponse:
        """So that support can debug from the screenshot (added during an incident)."""
        trace = "".join(traceback.format_exception(error))
        return problem(500, "internal-error", "Internal Server Error", repr(error), trace=trace)
