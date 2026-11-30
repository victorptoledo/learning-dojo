from collections.abc import Iterable

from customer import Customer
from customer_spec import CustomerSpec, active, in_country, min_orders


class CustomerRepository:
    """Customers kept in memory, queried by specification. The old finders are one-line specs."""

    def __init__(self, customers: Iterable[Customer]) -> None:
        self._customers = tuple(customers)

    def find_all(self, spec: CustomerSpec) -> list[Customer]:
        return [customer for customer in self._customers if spec.is_satisfied_by(customer)]

    def count(self, spec: CustomerSpec) -> int:
        return len(self.find_all(spec))

    def find_active(self) -> list[Customer]:
        return self.find_all(active())

    def find_active_in_country(self, country: str) -> list[Customer]:
        return self.find_all(active() & in_country(country))

    def find_loyal_in_country(self, country: str, minimum: int) -> list[Customer]:
        return self.find_all(active() & in_country(country) & min_orders(minimum))

    def find_dormant(self) -> list[Customer]:
        return self.find_all(~active() | ~min_orders(1))

    def count_active_outside(self, country: str) -> int:
        return self.count(active() & ~in_country(country))
