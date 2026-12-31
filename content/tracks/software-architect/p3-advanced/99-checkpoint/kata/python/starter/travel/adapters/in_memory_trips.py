from travel.domain.trip import Trip


class InMemoryTrips:
    def __init__(self) -> None:
        self._trips: dict[str, Trip] = {}

    def save(self, trip: Trip) -> None:
        self._trips[trip.id] = trip

    def find(self, trip_id: str) -> Trip:
        return self._trips[trip_id]
