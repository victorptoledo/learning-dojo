import pytest
from travel.domain.leg import Leg, TripStatus
from travel.domain.trip import Trip
from travel.domain.trip_events import TripCancelled, TripConfirmed
from travel.domain.trip_id import TripId

ID = TripId("t-1")
FLIGHT, HOTEL, CAR = Leg.FLIGHT, Leg.HOTEL, Leg.CAR


def new_trip(*legs: Leg) -> Trip:
    return Trip(ID, "Ada", legs)


def test_a_trip_id_is_never_blank():
    with pytest.raises(ValueError):
        TripId(" ")
    assert TripId("a") == TripId("a"), "a value object is equal by value"


@pytest.mark.parametrize(("traveller", "legs"), [(" ", [CAR]), ("Ada", []), ("Ada", [CAR, CAR])])
def test_a_request_needs_a_traveller_and_distinct_legs(traveller, legs):
    with pytest.raises(ValueError):
        Trip(ID, traveller, legs)


def test_a_new_trip_is_pending_and_waits_for_its_first_leg():
    trip = new_trip(HOTEL, FLIGHT)
    assert (trip.id, trip.traveller, trip.status) == (ID, "Ada", TripStatus.PENDING)
    assert list(trip.legs) == [HOTEL, FLIGHT], "legs are booked in the order requested"
    assert trip.next_leg is HOTEL
    assert trip.confirmation(HOTEL) is None
    assert trip.pull_events() == []


def test_the_requested_legs_cannot_be_changed_from_outside():
    legs = [FLIGHT]
    trip = Trip(ID, "Ada", legs)
    legs.append(CAR)
    assert list(trip.legs) == [FLIGHT], "the trip keeps its own copy"
    if hasattr(trip.legs, "append"):
        trip.legs.append(CAR)
    assert list(trip.legs) == [FLIGHT]


@pytest.mark.parametrize("name", ["id", "traveller", "status", "legs", "next_leg"])
def test_nothing_public_can_be_assigned(name):
    trip = new_trip(CAR)
    with pytest.raises(AttributeError):
        setattr(trip, name, getattr(trip, name))


def test_reserving_the_last_leg_confirms_the_trip_once():
    trip = new_trip(FLIGHT, CAR)
    trip.reserved(FLIGHT, "FL-1")
    assert trip.next_leg is CAR
    assert trip.pull_events() == [], "nothing happened yet for the outside world"
    trip.reserved(CAR, "CR-7")
    assert trip.status is TripStatus.CONFIRMED
    assert trip.confirmation(CAR) == "CR-7"
    assert trip.next_leg is None
    assert trip.pull_events() == [TripConfirmed(ID)]
    assert trip.pull_events() == [], "pulled events are forgotten"


def test_only_the_next_leg_can_be_reserved_and_a_refusal_changes_nothing():
    trip = new_trip(FLIGHT, HOTEL, CAR)
    with pytest.raises(RuntimeError, match="^expected flight, got hotel$"):
        trip.reserved(HOTEL, "HT-1")
    with pytest.raises(ValueError):
        trip.reserved(FLIGHT, " ")
    assert trip.confirmation(HOTEL) is None and trip.confirmation(FLIGHT) is None
    assert trip.next_leg is FLIGHT
    assert trip.status is TripStatus.PENDING


def test_cancelling_returns_the_reserved_legs_latest_first():
    trip = new_trip(FLIGHT, HOTEL, CAR)
    trip.reserved(FLIGHT, "FL-1")
    trip.reserved(HOTEL, "HT-2")
    assert list(trip.cancel("changed plans")) == [HOTEL, FLIGHT]
    assert trip.status is TripStatus.CANCELLED
    assert trip.next_leg is None
    assert trip.pull_events() == [TripCancelled(ID, "changed plans")]


def test_only_a_pending_trip_accepts_commands():
    confirmed = new_trip(CAR)
    confirmed.reserved(CAR, "CR-1")
    with pytest.raises(RuntimeError, match="^trip is confirmed$"):
        confirmed.cancel("too late")
    cancelled = new_trip(FLIGHT)
    assert list(cancelled.cancel("sick")) == []
    cancelled.pull_events()
    with pytest.raises(RuntimeError, match="^trip is cancelled$"):
        cancelled.reserved(FLIGHT, "FL-1")
    with pytest.raises(RuntimeError):
        cancelled.cancel("twice")
    assert cancelled.pull_events() == [], "a refused command records nothing"


def test_a_cancellation_needs_a_reason():
    trip = new_trip(FLIGHT)
    with pytest.raises(ValueError):
        trip.cancel(" ")
    assert trip.status is TripStatus.PENDING
