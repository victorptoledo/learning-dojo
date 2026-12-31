from travel.domain.trip import Trip
from travel.domain.trip_id import TripId


class InMemoryTrips:
    """Provides the port `Trips`."""

    def __init__(self) -> None:
        self._trips: dict[TripId, Trip] = {}

    def save(self, trip: Trip) -> None:
        self._trips[trip.id] = trip

    def find(self, trip_id: TripId) -> Trip | None:
        return self._trips.get(trip_id)
