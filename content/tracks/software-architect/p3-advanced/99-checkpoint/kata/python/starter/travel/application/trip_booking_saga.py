from travel.adapters.in_memory_trips import InMemoryTrips
from travel.domain.leg import Leg, TripStatus
from travel.domain.trip import Trip
from travel.messaging.suppliers import (
    Action,
    CommandBus,
    SupplierCommand,
    SupplierReply,
)


class TripBookingSaga:
    """Books a flight, a hotel and a car, one after the other."""

    def __init__(self, trips: InMemoryTrips, bus: CommandBus) -> None:
        self._trips = trips
        self._bus = bus

    def start(self, trip_id: str, traveller: str, legs: list[Leg]) -> None:
        self._trips.save(Trip(trip_id, traveller, legs))
        self._bus(SupplierCommand(Action.RESERVE, trip_id, legs[0]))

    def handle(self, reply: SupplierReply) -> None:
        trip = self._trips.find(reply.trip_id)
        trip.apply(reply)
        # When a supplier refuses, the trip is cancelled. What about the legs already reserved?
        if trip.status is TripStatus.PENDING:
            following = trip.legs[trip.legs.index(reply.leg) + 1]
            self._bus(SupplierCommand(Action.RESERVE, trip.id, following))
