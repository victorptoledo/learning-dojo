from collections.abc import Iterable

from travel.domain.leg import Leg, TripStatus
from travel.domain.trip_events import TripCancelled, TripConfirmed, TripEvent
from travel.domain.trip_id import TripId


class Trip:
    """The aggregate root: a trip owns its reservations and decides what must be released."""

    def __init__(self, id: TripId, traveller: str, legs: Iterable[Leg]) -> None:
        self._id = id
        self._traveller = traveller
        self._legs = tuple(legs)
        self._confirmations: dict[Leg, str] = {}
        self._status = TripStatus.PENDING
        self._events: list[TripEvent] = []
        if not traveller.strip():
            raise ValueError("a traveller is required")
        if not self._legs or len(set(self._legs)) != len(self._legs):
            raise ValueError("a trip needs at least one leg, and each leg at most once")

    @property
    def id(self) -> TripId:
        return self._id

    @property
    def traveller(self) -> str:
        return self._traveller

    @property
    def status(self) -> TripStatus:
        return self._status

    @property
    def legs(self) -> tuple[Leg, ...]:
        return self._legs

    def confirmation(self, leg: Leg) -> str | None:
        return self._confirmations.get(leg)

    @property
    def next_leg(self) -> Leg | None:
        """The leg to reserve next, while the trip is pending."""
        if self._status is not TripStatus.PENDING:
            return None
        return next(leg for leg in self._legs if leg not in self._confirmations)

    def reserved(self, leg: Leg, confirmation: str) -> None:
        self._require_pending()
        if leg is not self.next_leg:
            raise RuntimeError(f"expected {self.next_leg}, got {leg}")
        if not confirmation.strip():
            raise ValueError("a confirmation is required")
        self._confirmations[leg] = confirmation
        if len(self._confirmations) == len(self._legs):
            self._status = TripStatus.CONFIRMED
            self._events.append(TripConfirmed(self._id))

    def cancel(self, reason: str) -> list[Leg]:
        """Cancels the trip and returns the legs to release, the latest reservation first."""
        self._require_pending()
        if not reason.strip():
            raise ValueError("a reason is required")
        self._status = TripStatus.CANCELLED
        self._events.append(TripCancelled(self._id, reason))
        return list(reversed(self._confirmations))

    def pull_events(self) -> list[TripEvent]:
        pulled, self._events = self._events, []
        return pulled

    def _require_pending(self) -> None:
        if self._status is not TripStatus.PENDING:
            raise RuntimeError(f"trip is {self._status}")
