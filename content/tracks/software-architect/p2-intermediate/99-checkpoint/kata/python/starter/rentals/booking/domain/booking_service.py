from legacy.crm import CrmClient

from rentals.billing.internal.ledger import Ledger
from rentals.booking.domain.booking import Booking, BookingRefusedError


class BookingService:
    """Takes bookings. It speaks the CRM's language and writes into billing's ledger."""

    def __init__(self, crm: CrmClient, ledger: Ledger) -> None:
        self._crm = crm
        self._ledger = ledger

    def book(
        self, booking_id: str, customer_id: str, vehicle: str, days: int, daily_rate_cents: int
    ) -> Booking:
        if days < 1:
            raise ValueError(f"bad number of days {days}")
        record = self._crm.fetch_customer(customer_id)
        if record is None:
            raise ValueError(f"unknown customer {customer_id}")
        if record["STAT_CD"] == "S":
            raise BookingRefusedError("customer is suspended")
        if record["STAT_CD"] == "X":
            raise BookingRefusedError("customer is closed")
        price = days * daily_rate_cents
        if record["SEG"] == "02":
            price = price * 9 // 10
        if price > int(record["CRDT_LMT"]):
            raise BookingRefusedError("over credit limit")
        charge_id = self._ledger.post(customer_id, booking_id, price)
        return Booking(booking_id, customer_id, vehicle, days, price, charge_id)
