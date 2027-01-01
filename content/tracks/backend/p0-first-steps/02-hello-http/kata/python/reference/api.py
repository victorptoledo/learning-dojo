"""GET, HEAD and PUT /articles/{id}, with the HTTP rules of the README."""

from typing import Annotated

from articles import Article, ArticleStore, ArticleUpdate
from fastapi import Depends, FastAPI, Header, HTTPException, Response


def create_app(store: ArticleStore) -> FastAPI:
    app = FastAPI()

    @app.api_route("/articles/{id}", methods=["GET", "HEAD"], response_model=Article)
    def read(
        id: int, response: Response, if_none_match: Annotated[str | None, Header()] = None
    ) -> Article | Response:
        article = _found(store, id)
        etag = _etag(article)
        if if_none_match == etag:
            return Response(status_code=304, headers={"ETag": etag})
        response.headers["ETag"] = etag
        response.headers["Cache-Control"] = "max-age=60"
        return article

    @app.put("/articles/{id}", dependencies=[Depends(_json_only)])
    def replace(
        id: int,
        update: ArticleUpdate,
        response: Response,
        if_match: Annotated[str | None, Header()] = None,
    ) -> Article:
        article = _found(store, id)
        if if_match is not None and if_match != _etag(article):
            raise HTTPException(412, "the article changed since you read it")
        saved = store.update(article, update)
        response.headers["ETag"] = _etag(saved)
        return saved

    return app


def _json_only(content_type: Annotated[str, Header()] = "") -> None:
    if content_type.partition(";")[0].strip().lower() != "application/json":
        raise HTTPException(415, "send application/json")


def _found(store: ArticleStore, id: int) -> Article:
    article = store.find(id)
    if article is None:
        raise HTTPException(404, f"no article {id}")
    return article


def _etag(article: Article) -> str:
    return f'"v{article.version}"'
