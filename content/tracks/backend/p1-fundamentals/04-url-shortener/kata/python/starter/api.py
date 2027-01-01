"""The HTTP side of the url shortener."""

from fastapi import FastAPI
from problems import add_problem_handlers
from shortener import Shortener


def create_app(shortener: Shortener) -> FastAPI:
    app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)
    add_problem_handlers(app)
    # TODO: add the four endpoints of the README.

    return app
