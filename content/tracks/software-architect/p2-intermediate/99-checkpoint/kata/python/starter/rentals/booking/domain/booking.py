from dataclasses import dataclass


@dataclass(frozen=True)
class Booking:
    """Do not change it."""

    booking_id: str
    customer_id: str
    vehicle: str
    days: int
    price_cents: int
    charge_id: str


class BookingRefusedError(Exception):
    """The customer may not make this booking. The message says why."""
