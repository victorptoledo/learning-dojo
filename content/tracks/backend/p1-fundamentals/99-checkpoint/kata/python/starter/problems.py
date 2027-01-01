"""Problem details for the tracker errors. Written for you."""

from http import HTTPStatus

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from issues import TrackerError


def add_problem_handlers(app: FastAPI) -> None:
    def problem(status: int, detail: str) -> JSONResponse:
        body = {"title": HTTPStatus(status).phrase, "status": status, "detail": detail}
        return JSONResponse(body, status, media_type="application/problem+json")

    @app.exception_handler(TrackerError)
    def refused(request: Request, error: TrackerError) -> JSONResponse:
        return problem(error.status, str(error))

    @app.exception_handler(RequestValidationError)
    def invalid(request: Request, error: RequestValidationError) -> JSONResponse:
        return problem(400, str(error.errors()[0]["msg"]))
