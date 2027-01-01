import pytest
from legacy.crm import CrmClient
from rentals.app import Rentals, create
from rentals.billing.api import ChargeReceipt, ChargeRequest
from rentals.billing.internal.billing_service import BillingService
from rentals.booking.acl.crm_customer_directory import CrmCustomerDirectory
from rentals.booking.domain.booking import Booking, BookingRefusedError
from rentals.booking.domain.booking_service import BookingService
from rentals.booking.domain.customer import Customer, Standing


@pytest.fixture
def crm() -> CrmClient:
    crm = CrmClient()
    for number, name, status, limit, segment in (
        ("C-1", "LOVELACE, ADA", "A", "000050000", "01"),
        ("C-2", "HOPPER, GRACE BREWSTER", "A", "000100000", "02"),
        ("C-3", "BABBAGE, CHARLES", "S", "000100000", "01"),
        ("C-4", "TURING, ALAN", "X", "000100000", "01"),
        ("C-5", "KNUTH, DONALD", "P", "000100000", "01"),
    ):
        crm.load(number, {"CUST_NM": name, "STAT_CD": status, "CRDT_LMT": limit, "SEG": segment})
    return crm


@pytest.fixture
def rentals(crm) -> Rentals:
    return create(crm)


def test_the_acl_translates_names_standings_limits_and_segments(crm):
    find = CrmCustomerDirectory(crm).find
    assert find("C-1") == Customer("C-1", "Ada Lovelace", Standing.GOOD, 50_000, False)
    assert find("C-2") == Customer("C-2", "Grace Brewster Hopper", Standing.GOOD, 100_000, True)
    assert find("C-3").standing is Standing.SUSPENDED
    assert find("C-4").standing is Standing.CLOSED
    assert find("C-9") is None


def test_an_unknown_crm_status_is_an_error(crm):
    with pytest.raises(RuntimeError):
        CrmCustomerDirectory(crm).find("C-5")


def test_a_retail_booking_is_charged_in_full(rentals):
    booking = rentals.booking.book("B-1", "C-1", "VW Golf", 3, 5000)
    assert booking == Booking("B-1", "C-1", "VW Golf", 3, 15_000, "CH-1")
    assert rentals.billing.charges() == [ChargeReceipt("CH-1", "C-1", "B-1", 15_000)]


def test_business_customers_pay_ninety_percent_rounded_down(rentals):
    assert rentals.booking.book("B-2", "C-2", "Van", 3, 3333).price_cents == 8999


def test_the_credit_limit_is_checked_after_the_discount(rentals):
    book = rentals.booking.book
    book("B-3", "C-1", "Car", 10, 5000)
    book("B-5", "C-2", "Van", 10, 11_111)
    for customer, rate in (("C-1", 5001), ("C-2", 11_112)):
        with pytest.raises(BookingRefusedError, match="^over credit limit$"):
            book("B-6", customer, "Car", 10, rate)
    assert len(rentals.billing.charges()) == 2


def test_suspended_and_closed_customers_are_refused(rentals):
    for customer, reason in (("C-3", "customer is suspended"), ("C-4", "customer is closed")):
        with pytest.raises(BookingRefusedError, match=f"^{reason}$"):
            rentals.booking.book("B-7", customer, "Car", 1, 100)
    assert rentals.billing.charges() == []


def test_bad_input_is_rejected(rentals):
    with pytest.raises(ValueError, match="^unknown customer C-9$"):
        rentals.booking.book("B-9", "C-9", "Car", 1, 100)
    with pytest.raises(ValueError):
        rentals.booking.book("B-9", "C-1", "Car", 0, 100)
    assert rentals.billing.charges() == []


def test_booking_works_with_any_directory_and_billing():
    requests = []

    class AnyCustomer:
        def find(self, customer_id: str) -> Customer:
            return Customer(customer_id, "Someone", Standing.GOOD, 1000, False)

    class FakeBilling:
        def charge(self, request: ChargeRequest) -> ChargeReceipt:
            requests.append(request)
            return ChargeReceipt(
                "X-1", request.customer_id, request.reference, request.amount_cents
            )

        def charges(self) -> list[ChargeReceipt]:
            return []

    service = BookingService(AnyCustomer(), FakeBilling())
    assert service.book("B-1", "Z-1", "Bike", 2, 300).charge_id == "X-1"
    assert requests == [ChargeRequest("Z-1", "B-1", 600)]


def test_billing_numbers_its_charges():
    billing = BillingService()
    first = billing.charge(ChargeRequest("a", "r1", 10))
    second = billing.charge(ChargeRequest("b", "r2", 20))
    assert first == ChargeReceipt("CH-1", "a", "r1", 10)
    assert second == ChargeReceipt("CH-2", "b", "r2", 20)
    assert billing.charges() == [first, second]
