from typing import Protocol

from travel.domain.trip import Trip
from travel.domain.trip_id import TripId


class Trips(Protocol):
    """The repository port: one per aggregate."""

    def save(self, trip: Trip) -> None: ...

    def find(self, trip_id: TripId) -> Trip | None: ...
