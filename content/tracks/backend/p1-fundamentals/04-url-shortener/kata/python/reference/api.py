"""The HTTP side of the url shortener."""

from typing import Annotated

from fastapi import FastAPI, Query, Response
from fastapi.responses import RedirectResponse
from links import Link, NewLink
from problems import add_problem_handlers
from shortener import Shortener


def create_app(shortener: Shortener) -> FastAPI:
    app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)
    add_problem_handlers(app)

    @app.post("/links", status_code=201)
    def create(body: NewLink, response: Response) -> Link:
        link = shortener.create(body.url, body.code)
        response.headers["Location"] = f"/links/{link.code}"
        return link

    @app.get("/links/top")
    def top(limit: Annotated[int, Query(ge=1, le=100)] = 10) -> list[Link]:
        return shortener.top(limit)

    @app.get("/links/{code}")
    def stats(code: str) -> Link:
        return shortener.find(code)

    @app.get("/{code}")
    def follow(code: str) -> RedirectResponse:
        return RedirectResponse(shortener.follow(code), status_code=302)

    return app
