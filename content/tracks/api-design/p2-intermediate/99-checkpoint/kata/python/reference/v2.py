"""Version 2: the new model, under its own path. Same customers, another representation."""

from typing import Annotated

from customers import CamelModel, Customer, CustomerStatus, CustomerStore, Email
from fastapi import APIRouter, Response
from pydantic import Field, StringConstraints
from representation import IfNoneMatch, represent


class CustomerV2(CamelModel):
    id: int
    given_name: str
    family_name: str
    emails: list[str]
    phone_number: str | None
    status: CustomerStatus
    country: str | None


class SignupV2(CamelModel):
    given_name: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]
    family_name: str
    emails: list[Email] = Field(min_length=1)
    phone_number: str | None = None
    country: str = Field(pattern="^[A-Z]{2}$")


def router(store: CustomerStore) -> APIRouter:
    router = APIRouter(prefix="/v2/customers")

    @router.get("/{id}")
    def read(id: int, if_none_match: IfNoneMatch = None) -> Response:
        customer = store.get(id)
        return represent(_representation(customer), _headers(customer), if_none_match)

    @router.post("")
    def create(body: SignupV2) -> Response:
        customer = store.create(**body.model_dump())
        headers = {"Location": f"/v2/customers/{customer.id}", **_headers(customer)}
        return represent(_representation(customer), headers, status=201)

    return router


def _representation(customer: Customer) -> CustomerV2:
    return CustomerV2.model_validate(customer.model_dump())


def _headers(customer: Customer) -> dict[str, str]:
    return {"ETag": f'"v2-{customer.version}"'}
