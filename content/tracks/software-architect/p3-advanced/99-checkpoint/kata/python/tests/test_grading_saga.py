import pytest
from test_trip_saga import Recorder, release, reserve
from travel.adapters.in_memory_trips import InMemoryTrips
from travel.application.trip_booking_saga import TripBookingSaga
from travel.domain.leg import Leg, TripStatus
from travel.domain.trip import Trip
from travel.domain.trip_events import TripCancelled, TripConfirmed
from travel.domain.trip_id import TripId
from travel.messaging.suppliers import SupplierReply

FLIGHT, HOTEL, CAR = Leg.FLIGHT, Leg.HOTEL, Leg.CAR


class Agency(Recorder):
    """The saga on trips the tests can look at."""

    def __init__(self) -> None:
        super().__init__()
        self.trips = InMemoryTrips()
        self.saga = TripBookingSaga(
            self.trips,
            self.sent.append,
            self.events.append,
            lambda reply, reason: self.dead.append(f"{reply.message_id}: {reason}"),
        )

    def reserved(self, message_id: str, leg: Leg, code: str, trip_id: str = "t1") -> None:
        self.saga.handle(SupplierReply(message_id, trip_id, leg, True, code))

    def refused(self, message_id: str, leg: Leg, reason: str, trip_id: str = "t1") -> None:
        self.saga.handle(SupplierReply(message_id, trip_id, leg, False, reason))

    def trip(self, trip_id: str = "t1") -> Trip:
        trip = self.trips.find(TripId(trip_id))
        assert trip is not None, f"trip {trip_id} was not saved"
        return trip


@pytest.fixture
def agency() -> Agency:
    return Agency()


@pytest.fixture
def all_legs(agency) -> Agency:
    """Trip t1 has started, with every leg."""
    agency.saga.start("t1", "Ada", [FLIGHT, HOTEL, CAR])
    return agency


def test_start_saves_the_pending_trip_and_asks_for_the_first_leg(agency):
    assert agency.saga.start("t1", "Ada", [HOTEL, CAR]) == TripId("t1")
    assert agency.trip().status is TripStatus.PENDING
    assert agency.sent == [reserve("t1", HOTEL)]
    assert agency.events == []


def test_start_refuses_a_trip_that_exists_or_is_invalid(agency):
    agency.saga.start("t1", "Ada", [CAR])
    with pytest.raises(ValueError, match="^trip exists: t1$"):
        agency.saga.start("t1", "Grace", [FLIGHT])
    with pytest.raises(ValueError):
        agency.saga.start("t2", "Grace", [])
    assert agency.sent == [reserve("t1", CAR)], "a refused start sends nothing"
    assert agency.trips.find(TripId("t2")) is None


def test_the_happy_path_reserves_in_order_and_confirms_once(all_legs):
    all_legs.reserved("m1", FLIGHT, "FL-1")
    all_legs.reserved("m2", HOTEL, "HT-2")
    all_legs.reserved("m3", CAR, "CR-3")
    assert all_legs.sent == [reserve("t1", FLIGHT), reserve("t1", HOTEL), reserve("t1", CAR)]
    assert all_legs.events == [TripConfirmed(TripId("t1"))]
    assert all_legs.trip().confirmation(HOTEL) == "HT-2"


def test_a_refused_first_leg_cancels_without_releases(all_legs):
    all_legs.refused("m1", FLIGHT, "no seats")
    assert all_legs.sent == [reserve("t1", FLIGHT)]
    assert all_legs.events == [TripCancelled(TripId("t1"), "flight refused: no seats")]
    assert all_legs.trip().status is TripStatus.CANCELLED


def test_a_refused_last_leg_releases_the_others_latest_first(all_legs):
    all_legs.reserved("m1", FLIGHT, "FL-1")
    all_legs.reserved("m2", HOTEL, "HT-2")
    all_legs.refused("m3", CAR, "no cars")
    assert all_legs.sent[3:] == [release("t1", HOTEL), release("t1", FLIGHT)]
    assert all_legs.events == [TripCancelled(TripId("t1"), "car refused: no cars")]


def test_repeated_replies_are_processed_once(all_legs):
    for _ in range(2):
        all_legs.reserved("m1", FLIGHT, "FL-1")
    assert all_legs.sent == [reserve("t1", FLIGHT), reserve("t1", HOTEL)]
    for _ in range(2):
        all_legs.refused("m2", HOTEL, "full")
    assert all_legs.sent[2:] == [release("t1", FLIGHT)]
    assert len(all_legs.events) == 1
    assert all_legs.dead == [], "a duplicate is not an error"


def test_a_reply_for_an_unknown_trip_is_dead_lettered_once(agency):
    for _ in range(2):
        agency.reserved("m9", FLIGHT, "FL-1", trip_id="ghost")
    assert agency.dead == ["m9: unknown trip"]
    assert agency.sent == []


def test_a_reply_for_the_wrong_leg_is_dead_lettered_and_changes_nothing(all_legs):
    all_legs.reserved("m1", CAR, "CR-1")
    all_legs.refused("m2", HOTEL, "full")
    assert all_legs.dead == ["m1: unexpected reply for car", "m2: unexpected reply for hotel"]
    assert all_legs.sent == [reserve("t1", FLIGHT)]
    assert all_legs.trip().next_leg is FLIGHT
    assert all_legs.events == []


def test_a_reply_for_a_confirmed_trip_is_dead_lettered(agency):
    agency.saga.start("t1", "Ada", [CAR])
    agency.reserved("m1", CAR, "CR-1")
    agency.reserved("m2", CAR, "CR-2")
    assert agency.dead == ["m2: trip is confirmed"]
    assert agency.sent == [reserve("t1", CAR)]


def test_a_reservation_that_arrives_after_the_cancellation_is_released(all_legs):
    all_legs.reserved("m1", FLIGHT, "FL-1")
    all_legs.saga.cancel("t1", "changed plans")
    assert all_legs.sent[2:] == [release("t1", FLIGHT)]
    assert all_legs.events == [TripCancelled(TripId("t1"), "changed plans")]
    all_legs.reserved("m2", HOTEL, "HT-2")
    assert all_legs.sent[3:] == [release("t1", HOTEL)], "otherwise the room stays booked forever"
    assert all_legs.dead == []
    assert len(all_legs.events) == 1, "the trip is not cancelled twice"


def test_a_late_refusal_or_an_already_released_leg_does_nothing(all_legs):
    all_legs.reserved("m1", FLIGHT, "FL-1")
    all_legs.saga.cancel("t1", "changed plans")
    before = len(all_legs.sent)
    all_legs.refused("m2", HOTEL, "full")
    all_legs.reserved("m3", FLIGHT, "FL-1")
    assert len(all_legs.sent) == before
    assert all_legs.dead == []


def test_cancelling_an_unknown_or_confirmed_trip_is_refused(agency):
    with pytest.raises(ValueError, match="^unknown trip nope$"):
        agency.saga.cancel("nope", "x")
    agency.saga.start("t1", "Ada", [CAR])
    agency.reserved("m1", CAR, "CR-1")
    with pytest.raises(RuntimeError):
        agency.saga.cancel("t1", "too late")
    assert agency.sent == [reserve("t1", CAR)]
    assert len(agency.events) == 1


def test_trips_are_independent(agency):
    agency.saga.start("a", "Ada", [FLIGHT, CAR])
    agency.saga.start("b", "Bob", [FLIGHT, CAR])
    agency.reserved("m1", FLIGHT, "FL-1", trip_id="a")
    agency.refused("m2", FLIGHT, "no seats", trip_id="b")
    agency.reserved("m3", CAR, "CR-1", trip_id="a")
    assert agency.trip("a").status is TripStatus.CONFIRMED
    assert agency.trip("b").status is TripStatus.CANCELLED
    assert agency.events == [
        TripCancelled(TripId("b"), "flight refused: no seats"),
        TripConfirmed(TripId("a")),
    ]
