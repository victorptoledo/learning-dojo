"""The documents, in memory. Written for you."""

import threading
from datetime import UTC, datetime, timedelta
from typing import Annotated

from pydantic import BaseModel, ConfigDict, StringConstraints
from pydantic.alias_generators import to_camel


class CamelModel(BaseModel):
    """The names are `updated_at` in Python and `updatedAt` in JSON."""

    model_config = ConfigDict(alias_generator=to_camel, populate_by_name=True, frozen=True)


class DocumentRequest(CamelModel):
    """The new content of a document."""

    title: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]
    body: str


class Document(CamelModel):
    """The version goes up by one on every change; `updated_at` has whole seconds."""

    id: str
    title: str
    body: str
    version: int
    updated_at: datetime


class DocumentNotFound(Exception):
    """404."""

    def __init__(self, id: str) -> None:
        super().__init__(f"document {id} does not exist")


class PreconditionRequired(Exception):
    """428: a change was sent without If-Match."""

    def __init__(self) -> None:
        super().__init__(
            "send If-Match with the ETag you last read, so a change cannot overwrite another one"
        )


class PreconditionFailed(Exception):
    """412: the document is not the one the client read."""

    def __init__(self, id: str) -> None:
        super().__init__(
            f"document {id} changed since you read it; read it again and reapply your change"
        )


class DocumentStore:
    """Seeded with "readme", "changelog" and "license" (version 1, updated 2026-04-01T12:00:00Z).
    Every change raises the version by one and moves `updated_at` forward by at least a second."""

    def __init__(self) -> None:
        seeded = datetime(2026, 4, 1, 12, tzinfo=UTC)
        self._documents = {
            id: Document(id=id, title=id.upper(), body=f"The {id}.", version=1, updated_at=seeded)
            for id in ("readme", "changelog", "license")
        }
        self._next_id = 1
        self._lock = threading.Lock()

    def get(self, id: str) -> Document:
        document = self._documents.get(id)
        if document is None:
            raise DocumentNotFound(id)
        return document

    def create(self, request: DocumentRequest) -> Document:
        with self._lock:
            id = f"doc-{self._next_id}"
            self._next_id += 1
            now = datetime.now(UTC).replace(microsecond=0)
            document = Document(id=id, **request.model_dump(), version=1, updated_at=now)
            self._documents[id] = document
            return document

    def replace(self, read: Document, request: DocumentRequest) -> Document:
        """Changes the document, unless it is no longer the one you read."""
        with self._lock:
            self._check(read)
            now = datetime.now(UTC).replace(microsecond=0)
            changed = Document(
                id=read.id,
                **request.model_dump(),
                version=read.version + 1,
                updated_at=max(now, read.updated_at + timedelta(seconds=1)),
            )
            self._documents[read.id] = changed
            return changed

    def delete(self, read: Document) -> None:
        """Deletes the document, unless it is no longer the one you read."""
        with self._lock:
            self._check(read)
            del self._documents[read.id]

    def _check(self, read: Document) -> None:
        if self.get(read.id).version != read.version:
            raise PreconditionFailed(read.id)
