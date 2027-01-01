"""Problem details. Written for you."""

from customers import CustomerNotFound
from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse


def add_problem_handlers(app: FastAPI) -> None:
    @app.exception_handler(CustomerNotFound)
    def not_found(request: Request, error: CustomerNotFound) -> JSONResponse:
        return _problem(request, 404, "customer-not-found", "Customer not found", str(error))

    @app.exception_handler(RequestValidationError)
    def invalid(request: Request, error: RequestValidationError) -> JSONResponse:
        first = error.errors()[0]
        detail = f"{first['loc'][-1]}: {first['msg']}"
        return _problem(request, 400, "validation-error", "Invalid request", detail)


def _problem(request: Request, status: int, kind: str, title: str, detail: str) -> JSONResponse:
    body = {
        "type": f"https://api.dojo.example/problems/{kind}",
        "title": title,
        "status": status,
        "detail": detail,
        "instance": request.url.path,
    }
    return JSONResponse(body, status, media_type="application/problem+json")
