from rentals.billing.api import Billing, ChargeRequest
from rentals.booking.domain.booking import Booking, BookingRefusedError
from rentals.booking.domain.customer import CustomerDirectory, Standing


class BookingService:
    """Takes bookings, in booking's own language."""

    def __init__(self, customers: CustomerDirectory, billing: Billing) -> None:
        self._customers = customers
        self._billing = billing

    def book(
        self, booking_id: str, customer_id: str, vehicle: str, days: int, daily_rate_cents: int
    ) -> Booking:
        if days < 1:
            raise ValueError(f"bad number of days {days}")
        customer = self._customers.find(customer_id)
        if customer is None:
            raise ValueError(f"unknown customer {customer_id}")
        if customer.standing is not Standing.GOOD:
            raise BookingRefusedError(f"customer is {customer.standing.name.lower()}")
        price = days * daily_rate_cents
        if customer.business:
            price = price * 9 // 10
        if price > customer.credit_limit_cents:
            raise BookingRefusedError("over credit limit")
        receipt = self._billing.charge(ChargeRequest(customer_id, booking_id, price))
        return Booking(booking_id, customer_id, vehicle, days, price, receipt.charge_id)
