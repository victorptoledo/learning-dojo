"""A question about customers, as data. The same spec is answered in memory by `is_satisfied_by`
and turned into SQL by `customer_queries.where`. Combine specs with &, | and ~."""

from dataclasses import dataclass
from typing import assert_never

from customer import Customer


class CustomerSpec:
    def __and__(self, other: "CustomerSpec") -> "CustomerSpec":
        return And(self, other)

    def __or__(self, other: "CustomerSpec") -> "CustomerSpec":
        return Or(self, other)

    def __invert__(self) -> "CustomerSpec":
        return Not(self)

    def is_satisfied_by(self, customer: Customer) -> bool:
        """The in-memory interpreter."""
        match self:
            case IsActive():
                return customer.active
            case InCountry(country):
                return customer.country == country
            case MinOrders(count):
                return customer.orders >= count
            case And(left, right):
                return left.is_satisfied_by(customer) and right.is_satisfied_by(customer)
            case Or(left, right):
                return left.is_satisfied_by(customer) or right.is_satisfied_by(customer)
            case Not(spec):
                return not spec.is_satisfied_by(customer)
            case other:
                assert_never(other)  # type: ignore[arg-type]


@dataclass(frozen=True)
class IsActive(CustomerSpec):
    pass


@dataclass(frozen=True)
class InCountry(CustomerSpec):
    country: str


@dataclass(frozen=True)
class MinOrders(CustomerSpec):
    count: int


@dataclass(frozen=True)
class And(CustomerSpec):
    left: CustomerSpec
    right: CustomerSpec


@dataclass(frozen=True)
class Or(CustomerSpec):
    left: CustomerSpec
    right: CustomerSpec


@dataclass(frozen=True)
class Not(CustomerSpec):
    spec: CustomerSpec


def active() -> CustomerSpec:
    return IsActive()


def in_country(country: str) -> CustomerSpec:
    return InCountry(country)


def min_orders(count: int) -> CustomerSpec:
    """Orders >= count."""
    return MinOrders(count)
