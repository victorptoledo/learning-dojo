"""Problem details for the order errors. Written for you."""

from http import HTTPStatus

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from orders import OrderRefused


def add_problem_handlers(app: FastAPI) -> None:
    def problem(status: int, detail: str) -> JSONResponse:
        body = {"title": HTTPStatus(status).phrase, "status": status, "detail": detail}
        return JSONResponse(body, status, media_type="application/problem+json")

    @app.exception_handler(OrderRefused)
    def refused(request: Request, error: OrderRefused) -> JSONResponse:
        return problem(422, str(error))

    @app.exception_handler(RequestValidationError)
    def invalid(request: Request, error: RequestValidationError) -> JSONResponse:
        return problem(400, str(error.errors()[0]["msg"]))
