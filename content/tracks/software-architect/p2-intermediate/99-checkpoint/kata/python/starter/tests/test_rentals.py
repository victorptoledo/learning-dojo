import pytest
from legacy.crm import CrmClient
from rentals.app import create
from rentals.booking.acl.crm_customer_directory import CrmCustomerDirectory
from rentals.booking.domain.booking import Booking
from rentals.booking.domain.customer import Customer, Standing


@pytest.fixture
def ada() -> CrmClient:
    crm = CrmClient()
    crm.load(
        "C-1",
        {"CUST_NM": "LOVELACE, ADA", "STAT_CD": "A", "CRDT_LMT": "000050000", "SEG": "01"},
    )
    return crm


def test_the_crm_record_is_translated(ada):
    expected = Customer("C-1", "Ada Lovelace", Standing.GOOD, 50_000, False)
    assert CrmCustomerDirectory(ada).find("C-1") == expected


def test_a_booking_is_charged(ada):
    rentals = create(ada)
    booking = rentals.booking.book("B-1", "C-1", "VW Golf", 3, 5000)
    assert booking == Booking("B-1", "C-1", "VW Golf", 3, 15_000, "CH-1")
    assert len(rentals.billing.charges()) == 1
