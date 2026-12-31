"""Do not change it."""

from enum import StrEnum


class Leg(StrEnum):
    """One part of a trip, booked with its own supplier."""

    FLIGHT = "flight"
    HOTEL = "hotel"
    CAR = "car"


class TripStatus(StrEnum):
    PENDING = "pending"
    CONFIRMED = "confirmed"
    CANCELLED = "cancelled"
