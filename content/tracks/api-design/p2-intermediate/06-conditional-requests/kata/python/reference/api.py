"""The documents API."""

import re
from email.utils import format_datetime, parsedate_to_datetime
from typing import Annotated

from documents import (
    Document,
    DocumentRequest,
    DocumentStore,
    PreconditionFailed,
    PreconditionRequired,
)
from fastapi import FastAPI, Header, Response
from problems import add_problem_handlers

ENTITY_TAG = re.compile(r'(?:W/)?"[^"]*"|\*')

IfMatch = Annotated[str | None, Header()]
IfNoneMatch = Annotated[str | None, Header()]
IfModifiedSince = Annotated[str | None, Header()]


def create_app(store: DocumentStore) -> FastAPI:
    app = FastAPI()
    add_problem_handlers(app)

    @app.get("/documents/{id}", response_model=Document)
    def read(
        id: str,
        response: Response,
        if_none_match: IfNoneMatch = None,
        if_modified_since: IfModifiedSince = None,
    ) -> Document | Response:
        document = store.get(id)
        if _is_current(document, if_none_match, if_modified_since):
            return Response(status_code=304, headers=_validators(document))
        response.headers.update(_validators(document))
        return document

    @app.post("/documents", status_code=201)
    def create(body: DocumentRequest, response: Response) -> Document:
        document = store.create(body)
        response.headers["Location"] = f"/documents/{document.id}"
        response.headers.update(_validators(document))
        return document

    @app.put("/documents/{id}")
    def replace(
        id: str, body: DocumentRequest, response: Response, if_match: IfMatch = None
    ) -> Document:
        changed = store.replace(_matching(store.get(id), if_match), body)
        response.headers.update(_validators(changed))
        return changed

    @app.delete("/documents/{id}", status_code=204)
    def delete(id: str, if_match: IfMatch = None) -> None:
        store.delete(_matching(store.get(id), if_match))

    return app


def _etag(document: Document) -> str:
    return f'"{document.version}"'


def _validators(document: Document) -> dict[str, str]:
    return {
        "ETag": _etag(document),
        "Last-Modified": format_datetime(document.updated_at, usegmt=True),
        "Cache-Control": "no-cache, private",
    }


def _is_current(document: Document, none_match: str | None, modified_since: str | None) -> bool:
    """True if the client already has this version of the document."""
    if none_match is not None:
        tags = {tag.removeprefix("W/") for tag in ENTITY_TAG.findall(none_match)}
        return not tags.isdisjoint({"*", _etag(document)})
    if modified_since is None:
        return False
    try:
        return document.updated_at <= parsedate_to_datetime(modified_since)
    except ValueError, TypeError:
        return False  # not an HTTP date: ignore it


def _matching(document: Document, if_match: str | None) -> Document:
    """The document, if it is the one the client read. A weak tag never matches."""
    if if_match is None:
        raise PreconditionRequired
    if {"*", _etag(document)}.isdisjoint(ENTITY_TAG.findall(if_match)):
        raise PreconditionFailed(document.id)
    return document
