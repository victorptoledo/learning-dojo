"""The documents API."""

from documents import Document, DocumentRequest, DocumentStore
from fastapi import FastAPI, Response
from problems import add_problem_handlers


def create_app(store: DocumentStore) -> FastAPI:
    # TODO: send validators, answer 304 to a client that is up to date, and change a document only
    # for a client that knows its current version.
    app = FastAPI()
    add_problem_handlers(app)

    @app.get("/documents/{id}")
    def read(id: str) -> Document:
        return store.get(id)

    @app.post("/documents", status_code=201)
    def create(body: DocumentRequest, response: Response) -> Document:
        document = store.create(body)
        response.headers["Location"] = f"/documents/{document.id}"
        return document

    @app.put("/documents/{id}")
    def replace(id: str, body: DocumentRequest) -> Document:
        return store.replace(store.get(id), body)

    @app.delete("/documents/{id}", status_code=204)
    def delete(id: str) -> None:
        store.delete(store.get(id))

    return app
