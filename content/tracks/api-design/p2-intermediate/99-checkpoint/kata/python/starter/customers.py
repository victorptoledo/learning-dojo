"""The customers, in memory. Written for you."""

import threading
from enum import StrEnum
from typing import Annotated

from pydantic import BaseModel, ConfigDict, StringConstraints
from pydantic.alias_generators import to_camel

Email = Annotated[str, StringConstraints(pattern=r"^[^@\s]+@[^@\s]+\.[^@\s]+$")]


class CamelModel(BaseModel):
    """The names are `given_name` in Python and `givenName` in JSON."""

    model_config = ConfigDict(alias_generator=to_camel, populate_by_name=True, frozen=True)


class CustomerStatus(StrEnum):
    """SUSPENDED is new: clients of the first API version only know ACTIVE and INACTIVE."""

    ACTIVE = "ACTIVE"
    INACTIVE = "INACTIVE"
    SUSPENDED = "SUSPENDED"


class Customer(CamelModel):
    """The customer as the business models it now: split names, several emails (the first is the
    primary one), a status that can also be SUSPENDED, and a country (ISO 3166 alpha-2, or None
    when unknown). The version goes up on every change."""

    id: int
    given_name: str
    family_name: str
    emails: list[str]
    phone_number: str | None
    status: CustomerStatus
    country: str | None
    version: int = 1


class CustomerNotFound(Exception):
    def __init__(self, id: int) -> None:
        super().__init__(f"customer {id} does not exist")


class CustomerStore:
    """Seeded with customers 1 to 3."""

    def __init__(self) -> None:
        self._customers: dict[int, Customer] = {}
        self._lock = threading.Lock()
        self.create("Ada", "Lovelace", ["ada@example.com"], "+44 20 7946 0001", "GB")
        emails = ["linus@example.org", "lt@example.com"]
        inactive, suspended = CustomerStatus.INACTIVE, CustomerStatus.SUSPENDED
        self.create("Linus", "Torvalds", emails, "+358 9 0000 0002", "FI", inactive)
        self.create("Grace", "Hopper", ["grace@example.mil"], None, "US", suspended)

    def get(self, id: int) -> Customer:
        if id not in self._customers:
            raise CustomerNotFound(id)
        return self._customers[id]

    def create(
        self,
        given_name: str,
        family_name: str,
        emails: list[str],
        phone_number: str | None,
        country: str | None,
        status: CustomerStatus = CustomerStatus.ACTIVE,
    ) -> Customer:
        """A new customer, version 1."""
        with self._lock:
            customer = Customer(
                id=len(self._customers) + 1,
                given_name=given_name,
                family_name=family_name,
                emails=emails,
                phone_number=phone_number,
                status=status,
                country=country,
            )
            self._customers[customer.id] = customer
            return customer
