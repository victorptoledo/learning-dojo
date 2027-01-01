"""The customers API."""

from customers import CamelModel, Customer, CustomerStore, Email
from fastapi import FastAPI, Response
from problems import add_problem_handlers
from pydantic import Field


class Signup(CamelModel):
    """What a client sends to sign up."""

    given_name: str = Field(min_length=1)
    family_name: str
    emails: list[Email] = Field(min_length=1)
    phone_number: str | None = None
    country: str = Field(pattern="^[A-Z]{2}$")


def create_app(store: CustomerStore) -> FastAPI:
    # TODO: this broke the clients of version 1. Give each version its own representation.
    app = FastAPI()
    add_problem_handlers(app)

    @app.get("/customers/{id}")
    def read(id: int) -> Customer:
        return store.get(id)

    @app.post("/customers", status_code=201)
    def create(body: Signup, response: Response) -> Customer:
        customer = store.create(**body.model_dump())
        response.headers["Location"] = f"/customers/{customer.id}"
        return customer

    return app
