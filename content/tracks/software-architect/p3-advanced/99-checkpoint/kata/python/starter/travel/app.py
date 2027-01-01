"""The composition root."""

from travel.adapters.in_memory_trips import InMemoryTrips
from travel.application.trip_booking_saga import TripBookingSaga
from travel.messaging.suppliers import CommandBus


def create(bus: CommandBus) -> TripBookingSaga:
    return TripBookingSaga(InMemoryTrips(), bus)
