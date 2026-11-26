from collections.abc import Iterable

from customer import Customer
from customer_spec import CustomerSpec


class CustomerRepository:
    """Naive: find_all and count use the specs, but the old finders were left as they were, each
    repeating the conditions. The structure tests must catch it."""

    def __init__(self, customers: Iterable[Customer]) -> None:
        self._customers = tuple(customers)

    def find_all(self, spec: CustomerSpec) -> list[Customer]:
        return [customer for customer in self._customers if spec.is_satisfied_by(customer)]

    def count(self, spec: CustomerSpec) -> int:
        return len(self.find_all(spec))

    def find_active(self) -> list[Customer]:
        found = []
        for customer in self._customers:
            if customer.active:
                found.append(customer)
        return found

    def find_active_in_country(self, country: str) -> list[Customer]:
        found = []
        for customer in self._customers:
            if customer.active and customer.country == country:
                found.append(customer)
        return found

    def find_loyal_in_country(self, country: str, min_orders: int) -> list[Customer]:
        found = []
        for customer in self._customers:
            if customer.active and customer.country == country and customer.orders >= min_orders:
                found.append(customer)
        return found

    def find_dormant(self) -> list[Customer]:
        found = []
        for customer in self._customers:
            if not customer.active or customer.orders < 1:
                found.append(customer)
        return found

    def count_active_outside(self, country: str) -> int:
        count = 0
        for customer in self._customers:
            if customer.active and customer.country != country:
                count += 1
        return count
