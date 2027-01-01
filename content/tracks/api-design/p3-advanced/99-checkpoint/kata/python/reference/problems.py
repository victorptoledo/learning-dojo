"""Problem details (RFC 9457) for every problem of the exports API."""

from collections.abc import Mapping

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

TYPES = "https://api.dojo.example/problems/"


def problem(
    status: int, kind: str, title: str, detail: str, headers: Mapping[str, str] | None = None
) -> JSONResponse:
    body = {"type": TYPES + kind, "title": title, "status": status, "detail": detail}
    return JSONResponse(body, status, headers, media_type="application/problem+json")


class InsufficientScope(Exception):
    def __init__(self, scope: str) -> None:
        super().__init__(f"this API key needs the scope {scope}")
        self.scope = scope


class ExportNotFound(Exception):
    def __init__(self, export_id: str) -> None:
        super().__init__(f"no export {export_id}")


def add_problem_handlers(app: FastAPI) -> None:
    @app.exception_handler(RequestValidationError)
    def invalid(request: Request, error: RequestValidationError) -> JSONResponse:
        first = error.errors()[0]
        field = ".".join(str(part) for part in first["loc"])
        return problem(400, "invalid-request", "Invalid request", f"{field}: {first['msg']}")

    @app.exception_handler(InsufficientScope)
    def insufficient_scope(request: Request, error: InsufficientScope) -> JSONResponse:
        challenge = f'Bearer error="insufficient_scope", scope="{error.scope}"'
        headers = {"WWW-Authenticate": challenge}
        return problem(403, "insufficient-scope", "Insufficient scope", str(error), headers)

    @app.exception_handler(ExportNotFound)
    def export_not_found(request: Request, error: ExportNotFound) -> JSONResponse:
        return problem(404, "export-not-found", "Export not found", str(error))
