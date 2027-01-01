"""Problem details for the feed's errors. Written for you."""

from typing import Any

from events import InvalidCursor, InvalidParameter
from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

TYPES = "https://api.dojo.example/problems/"


def add_problem_handlers(app: FastAPI) -> None:
    @app.exception_handler(InvalidCursor)
    def invalid_cursor(request: Request, error: InvalidCursor) -> JSONResponse:
        return _problem(request, "invalid-cursor", "Invalid cursor", str(error))

    @app.exception_handler(InvalidParameter)
    def invalid_parameter(request: Request, error: InvalidParameter) -> JSONResponse:
        title = "Invalid query parameter"
        return _problem(request, "invalid-parameter", title, str(error), parameter=error.parameter)

    @app.exception_handler(RequestValidationError)
    def not_a_number(request: Request, error: RequestValidationError) -> JSONResponse:
        name = str(error.errors()[0]["loc"][-1])
        detail = str(error.errors()[0]["msg"])
        title = "Invalid query parameter"
        return _problem(request, "invalid-parameter", title, detail, parameter=name)


def _problem(
    request: Request, kind: str, title: str, detail: str, **extensions: Any
) -> JSONResponse:
    body = {
        "type": TYPES + kind,
        "title": title,
        "status": 400,
        "detail": detail,
        "instance": request.url.path,
        **extensions,
    }
    return JSONResponse(body, 400, media_type="application/problem+json")
