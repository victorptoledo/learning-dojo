"""Version 1, frozen: the representation the mobile app knows, computed from the new model, and
marked deprecated with a sunset date and a link to its successor."""

from typing import Annotated, Literal, Self

from customers import CamelModel, Customer, CustomerStatus, CustomerStore, Email
from fastapi import APIRouter, Response
from pydantic import StringConstraints
from representation import IfNoneMatch, represent

# RFC 9745: 2026-11-01T00:00:00Z as a structured-field date.
DEPRECATION = "@1793491200"
# RFC 8594: after this date version 1 may stop answering.
SUNSET = "Tue, 01 Jun 2027 00:00:00 GMT"
MIGRATION_GUIDE = '<https://api.dojo.example/docs/migrate-to-v2>; rel="deprecation"'


class CustomerV1(CamelModel):
    """What version 1 clients read."""

    id: int
    name: str
    email: str
    phone: str | None
    status: Literal["ACTIVE", "INACTIVE"]

    @classmethod
    def of(cls, customer: Customer) -> Self:
        active = customer.status is CustomerStatus.ACTIVE
        return cls(
            id=customer.id,
            name=f"{customer.given_name} {customer.family_name}".strip(),
            email=customer.emails[0],
            phone=customer.phone_number,
            # Old clients have a closed enum: the new SUSPENDED is, for them, INACTIVE.
            status="ACTIVE" if active else "INACTIVE",
        )


class SignupV1(CamelModel):
    """What version 1 clients send."""

    name: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]
    email: Email
    phone: str | None = None


def router(store: CustomerStore) -> APIRouter:
    router = APIRouter(prefix="/customers")

    @router.get("/{id}")
    def read(id: int, if_none_match: IfNoneMatch = None) -> Response:
        customer = store.get(id)
        return represent(CustomerV1.of(customer), _headers(customer), if_none_match)

    @router.post("")
    def create(body: SignupV1) -> Response:
        given_name, _, family_name = body.name.partition(" ")
        customer = store.create(given_name, family_name.strip(), [body.email], body.phone, None)
        headers = {"Location": f"/customers/{customer.id}", **_headers(customer)}
        return represent(CustomerV1.of(customer), headers, status=201)

    return router


def _headers(customer: Customer) -> dict[str, str]:
    successor = f'</v2/customers/{customer.id}>; rel="successor-version"'
    return {
        "ETag": f'"v1-{customer.version}"',
        "Deprecation": DEPRECATION,
        "Sunset": SUNSET,
        "Link": f"{successor}, {MIGRATION_GUIDE}",
    }
