"""The composition root."""

from collections.abc import Callable

from travel.adapters.in_memory_trips import InMemoryTrips
from travel.application.trip_booking_saga import TripBookingSaga
from travel.domain.trip_events import TripEvent
from travel.messaging.suppliers import CommandBus, DeadLetterChannel


def create(
    bus: CommandBus, publish: Callable[[TripEvent], None], dead_letters: DeadLetterChannel
) -> TripBookingSaga:
    return TripBookingSaga(InMemoryTrips(), bus, publish, dead_letters)
