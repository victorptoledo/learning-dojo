"""Problem details for the documents API. Written for you."""

from documents import DocumentNotFound, PreconditionFailed, PreconditionRequired
from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

PROBLEMS: dict[type[Exception], tuple[int, str, str]] = {
    DocumentNotFound: (404, "document-not-found", "Document not found"),
    PreconditionRequired: (428, "precondition-required", "Precondition required"),
    PreconditionFailed: (412, "precondition-failed", "Precondition failed"),
}


def add_problem_handlers(app: FastAPI) -> None:
    def problem(request: Request, status: int, kind: str, title: str, detail: str) -> JSONResponse:
        body = {
            "type": f"https://api.dojo.example/problems/{kind}",
            "title": title,
            "status": status,
            "detail": detail,
            "instance": request.url.path,
        }
        return JSONResponse(body, status, media_type="application/problem+json")

    def handle(request: Request, error: Exception) -> JSONResponse:
        return problem(request, *PROBLEMS[type(error)], str(error))

    for error in PROBLEMS:
        app.add_exception_handler(error, handle)

    @app.exception_handler(RequestValidationError)
    def invalid(request: Request, error: RequestValidationError) -> JSONResponse:
        detail = str(error.errors()[0]["msg"])
        return problem(request, 400, "validation-error", "Invalid request", detail)
