from travel.app import create
from travel.domain.leg import Leg
from travel.domain.trip_events import TripCancelled, TripConfirmed, TripEvent
from travel.domain.trip_id import TripId
from travel.messaging.suppliers import Action, SupplierCommand, SupplierReply


def reserve(trip_id: str, leg: Leg) -> SupplierCommand:
    return SupplierCommand(Action.RESERVE, trip_id, leg)


def release(trip_id: str, leg: Leg) -> SupplierCommand:
    return SupplierCommand(Action.RELEASE, trip_id, leg)


class Recorder:
    """A saga wired by the composition root, and everything it sent out."""

    def __init__(self) -> None:
        self.sent: list[SupplierCommand] = []
        self.events: list[TripEvent] = []
        self.dead: list[str] = []
        self.saga = create(
            self.sent.append,
            self.events.append,
            lambda reply, reason: self.dead.append(f"{reply.message_id}: {reason}"),
        )


def test_it_reserves_every_leg_in_turn_and_confirms():
    app = Recorder()
    app.saga.start("t1", "Ada", [Leg.FLIGHT, Leg.HOTEL])
    app.saga.handle(SupplierReply("m1", "t1", Leg.FLIGHT, True, "FL-9"))
    app.saga.handle(SupplierReply("m2", "t1", Leg.HOTEL, True, "HT-4"))
    assert app.sent == [reserve("t1", Leg.FLIGHT), reserve("t1", Leg.HOTEL)]
    assert app.events == [TripConfirmed(TripId("t1"))]


def test_a_refusal_releases_what_was_reserved():
    app = Recorder()
    app.saga.start("t2", "Grace", [Leg.FLIGHT, Leg.HOTEL, Leg.CAR])
    app.saga.handle(SupplierReply("m1", "t2", Leg.FLIGHT, True, "FL-1"))
    app.saga.handle(SupplierReply("m2", "t2", Leg.HOTEL, False, "fully booked"))
    assert app.sent[-1] == release("t2", Leg.FLIGHT)
    assert app.events == [TripCancelled(TripId("t2"), "hotel refused: fully booked")]


def test_a_repeated_reply_is_ignored():
    app = Recorder()
    app.saga.start("t3", "Linus", [Leg.FLIGHT, Leg.CAR])
    flight = SupplierReply("m1", "t3", Leg.FLIGHT, True, "FL-2")
    app.saga.handle(flight)
    app.saga.handle(flight)
    assert len(app.sent) == 2, "the car is asked for once"
    assert app.dead == []
