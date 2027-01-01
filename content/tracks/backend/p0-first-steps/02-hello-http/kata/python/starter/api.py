"""GET, HEAD and PUT /articles/{id}, with the HTTP rules of the README."""

from articles import ArticleStore
from fastapi import FastAPI


def create_app(store: ArticleStore) -> FastAPI:
    app = FastAPI()
    # TODO: add the routes.

    return app
