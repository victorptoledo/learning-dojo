"""An in-memory articles API that answers with the right status codes; see the README."""

import re
from dataclasses import dataclass

from http_messages import Method, Request, Response
from methods import is_safe

COLLECTION_METHODS = (Method.GET, Method.HEAD, Method.POST, Method.OPTIONS)
ITEM_METHODS = (
    Method.GET,
    Method.HEAD,
    Method.PUT,
    Method.PATCH,
    Method.DELETE,
    Method.OPTIONS,
)


@dataclass(frozen=True)
class _Article:
    title: str
    version: int = 1

    @property
    def etag(self) -> str:
        return f'"v{self.version}"'


class ArticlesApi:
    def __init__(self) -> None:
        self._articles: dict[int, _Article] = {}
        self._next_id = 1

    def seed(self, article_id: int, title: str) -> None:
        """Stores an article directly, as version 1, for tests and seed data."""
        self._store(article_id, _Article(title))

    def handle(self, request: Request) -> Response:
        item = re.fullmatch(r"/articles/([1-9][0-9]*)", request.path)
        if item is None and request.path != "/articles":
            return Response(404)
        if request.token not in ("reader", "writer"):
            return Response(401, {"WWW-Authenticate": "Bearer"})
        methods = COLLECTION_METHODS if item is None else ITEM_METHODS
        allow = {"Allow": ", ".join(methods)}
        if request.method not in methods:
            return Response(405, allow)
        if request.method is Method.OPTIONS:
            return Response(204, allow)
        if not is_safe(request.method) and request.token != "writer":
            return Response(403)
        if item is not None:
            return self._item(request, int(item[1]))
        if request.method is Method.POST:
            return self._write(self._next_id, request.body)
        ids = ",".join(map(str, sorted(self._articles)))
        return Response(200, body="" if request.method is Method.HEAD else ids)

    def _item(self, request: Request, article_id: int) -> Response:
        article = self._articles.get(article_id)
        if article is None and request.method is not Method.PUT:
            return Response(404)
        if request.if_match is not None and (article is None or request.if_match != article.etag):
            return Response(412)
        match request.method:
            case Method.GET:
                return Response(200, {"ETag": article.etag}, article.title)
            case Method.HEAD:
                return Response(200, {"ETag": article.etag})
            case Method.DELETE:
                del self._articles[article_id]
                return Response(204)
            case _:
                return self._write(article_id, request.body)

    def _write(self, article_id: int, body: str | None) -> Response:
        """Creates or replaces an article: 201 or 200."""
        title = (body or "").strip()
        if not 1 <= len(title) <= 80:
            return Response(422)
        if self._title_taken(title, article_id):
            return Response(409)
        old = self._articles.get(article_id)
        article = _Article(title, old.version + 1 if old else 1)
        self._store(article_id, article)
        headers = {"ETag": article.etag}
        if old:
            return Response(200, headers, title)
        return Response(201, headers | {"Location": f"/articles/{article_id}"}, title)

    def _store(self, article_id: int, article: _Article) -> None:
        self._articles[article_id] = article
        self._next_id = max(self._next_id, article_id + 1)

    def _title_taken(self, title: str, by_other_than: int) -> bool:
        return any(
            article.title.casefold() == title.casefold()
            for article_id, article in self._articles.items()
            if article_id != by_other_than
        )
