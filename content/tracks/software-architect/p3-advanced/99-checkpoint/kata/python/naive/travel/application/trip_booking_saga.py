from collections.abc import Callable, Iterable

from travel.domain.leg import Leg, TripStatus
from travel.domain.trip import Trip
from travel.domain.trip_events import TripEvent
from travel.domain.trip_id import TripId
from travel.domain.trips import Trips
from travel.messaging.suppliers import (
    Action,
    CommandBus,
    DeadLetterChannel,
    SupplierCommand,
    SupplierReply,
)


class TripBookingSaga:
    """The orchestrator of a trip.

    It reserves the legs one by one, and when a supplier refuses or the traveller cancels,
    releases what was reserved, latest first. Replies arrive at least once.
    """

    def __init__(
        self,
        trips: Trips,
        bus: CommandBus,
        publish: Callable[[TripEvent], None],
        dead_letters: DeadLetterChannel,
    ) -> None:
        self._trips = trips
        self._bus = bus
        self._publish = publish
        self._dead_letters = dead_letters
        self._processed: set[str] = set()

    def start(self, trip_id: str, traveller: str, legs: Iterable[Leg]) -> TripId:
        id = TripId(trip_id)
        if self._trips.find(id) is not None:
            raise ValueError(f"trip exists: {trip_id}")
        trip = Trip(id, traveller, legs)
        self._trips.save(trip)
        self._reserve_next(trip)
        return id

    def cancel(self, trip_id: str, reason: str) -> None:
        trip = self._trips.find(TripId(trip_id))
        if trip is None:
            raise ValueError(f"unknown trip {trip_id}")
        self._cancel(trip, reason)

    def handle(self, reply: SupplierReply) -> None:
        if reply.message_id in self._processed:
            return
        self._processed.add(reply.message_id)
        trip = self._trips.find(TripId(reply.trip_id))
        if trip is None:
            self._dead_letters(reply, "unknown trip")
            return
        match trip.status:
            case TripStatus.PENDING:
                self._on_pending(trip, reply)
            case TripStatus.CANCELLED:
                self._on_cancelled(trip, reply)
            case TripStatus.CONFIRMED:
                self._dead_letters(reply, "trip is confirmed")

    def _on_pending(self, trip: Trip, reply: SupplierReply) -> None:
        if reply.leg is not trip.next_leg:
            self._dead_letters(reply, f"unexpected reply for {reply.leg}")
        elif reply.reserved:
            trip.reserved(reply.leg, reply.detail)
            self._trips.save(trip)
            self._reserve_next(trip)
            self._publish_events(trip)
        else:
            self._cancel(trip, f"{reply.leg} refused: {reply.detail}")

    def _on_cancelled(self, trip: Trip, reply: SupplierReply) -> None:
        """A reservation that arrives after the cancellation would be orphaned: release it."""
        if reply.reserved and trip.confirmation(reply.leg) is None:
            self._bus(SupplierCommand(Action.RELEASE, trip.id.value, reply.leg))

    def _cancel(self, trip: Trip, reason: str) -> None:
        to_release = trip.cancel(reason)
        self._trips.save(trip)
        for leg in to_release:
            self._bus(SupplierCommand(Action.RELEASE, trip.id.value, leg))
        self._publish_events(trip)

    def _reserve_next(self, trip: Trip) -> None:
        if trip.next_leg is not None:
            self._bus(SupplierCommand(Action.RESERVE, trip.id.value, trip.next_leg))

    def _publish_events(self, trip: Trip) -> None:
        for event in trip.pull_events():
            self._publish(event)
