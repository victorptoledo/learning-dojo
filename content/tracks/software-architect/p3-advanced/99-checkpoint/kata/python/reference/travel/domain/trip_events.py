"""What happened to a trip, for whoever listens."""

from dataclasses import dataclass

from travel.domain.trip_id import TripId


@dataclass(frozen=True)
class TripConfirmed:
    trip_id: TripId


@dataclass(frozen=True)
class TripCancelled:
    trip_id: TripId
    reason: str


type TripEvent = TripConfirmed | TripCancelled
