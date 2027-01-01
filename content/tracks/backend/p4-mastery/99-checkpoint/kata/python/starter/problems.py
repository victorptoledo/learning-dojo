"""A request that is not valid is a 400 here. Written for you."""

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse


def add_problem_handlers(app: FastAPI) -> None:
    @app.exception_handler(RequestValidationError)
    def invalid(request: Request, error: RequestValidationError) -> JSONResponse:
        body = {"title": "Bad Request", "status": 400, "detail": str(error.errors()[0]["msg"])}
        return JSONResponse(body, 400, media_type="application/problem+json")
