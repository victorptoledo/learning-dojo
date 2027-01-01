"""Every error as an RFC 9457 problem detail."""

from typing import Any

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from orders import InvalidParameter, OrderNotCancellable, OrderNotFound

TYPES = "https://api.dojo.example/problems/"


def add_problem_handlers(app: FastAPI) -> None:

    @app.exception_handler(OrderNotFound)
    def not_found(request: Request, error: OrderNotFound) -> JSONResponse:
        return _problem(request, 404, "order-not-found", "Order not found", str(error))

    @app.exception_handler(OrderNotCancellable)
    def not_cancellable(request: Request, error: OrderNotCancellable) -> JSONResponse:
        title = "Order cannot be cancelled"
        return _problem(request, 409, "order-not-cancellable", title, str(error))

    @app.exception_handler(InvalidParameter)
    def invalid_parameter(request: Request, error: InvalidParameter) -> JSONResponse:
        title = "Invalid query parameter"
        name = error.parameter
        return _problem(request, 400, "invalid-parameter", title, str(error), parameter=name)

    @app.exception_handler(RequestValidationError)
    def invalid_request(request: Request, error: RequestValidationError) -> JSONResponse:
        errors = sorted(
            (
                {"pointer": "#/" + "/".join(map(str, item["loc"][1:])), "detail": item["msg"]}
                for item in error.errors()
            ),
            key=lambda item: item["pointer"],
        )
        detail = f"the request has {len(errors)} invalid field{'' if len(errors) == 1 else 's'}"
        return _problem(request, 400, "validation-error", "Invalid request", detail, errors=errors)


def _problem(
    request: Request, status: int, kind: str, title: str, detail: str, **extensions: Any
) -> JSONResponse:
    body = {
        "type": TYPES + kind,
        "title": title,
        "status": status,
        "detail": detail,
        "instance": request.url.path,
        **extensions,
    }
    return JSONResponse(body, status, media_type="application/problem+json")
