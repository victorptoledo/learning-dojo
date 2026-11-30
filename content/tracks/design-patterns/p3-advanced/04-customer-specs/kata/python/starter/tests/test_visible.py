"""Characterisation tests for the finders: they pass before and after the refactoring. Keep them
green while you move the code. (customer_queries changes its API; see README.md.)"""

from customer import Customer
from customer_repository import CustomerRepository

ANA = Customer("ana", "PT", True, 12)
BO = Customer("bo", "PT", True, 0)
CY = Customer("cy", "ES", True, 3)
DEE = Customer("dee", "PT", False, 40)

repository = CustomerRepository([ANA, BO, CY, DEE])


def test_finders_keep_insertion_order():
    assert repository.find_active() == [ANA, BO, CY]
    assert repository.find_active_in_country("PT") == [ANA, BO]
    assert repository.find_loyal_in_country("PT", 10) == [ANA]


def test_dormant_customers_are_inactive_or_never_ordered():
    assert repository.find_dormant() == [BO, DEE]
    assert repository.count_active_outside("PT") == 1
