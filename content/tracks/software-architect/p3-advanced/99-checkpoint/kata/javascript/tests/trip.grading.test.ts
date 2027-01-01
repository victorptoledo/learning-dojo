import assert from "node:assert/strict";
import { test } from "node:test";
import type { Leg } from "../travel/domain/leg.ts";
import { Trip } from "../travel/domain/trip.ts";
import { tripId } from "../travel/domain/tripId.ts";

const ID = tripId("t-1");
const newTrip = (...legs: Leg[]) => new Trip(ID, "Ada", legs);

test("a trip id is never blank", () => {
  assert.throws(() => tripId(" "), RangeError);
});

test("a request needs a traveller and distinct legs", () => {
  assert.throws(() => new Trip(ID, " ", ["car"]), RangeError);
  assert.throws(() => newTrip(), RangeError);
  assert.throws(() => newTrip("car", "car"), RangeError);
});

test("a new trip is pending and waits for its first leg", () => {
  const trip = newTrip("hotel", "flight");
  assert.deepEqual([trip.id, trip.traveller, trip.status], ["t-1", "Ada", "pending"]);
  assert.deepEqual(trip.legs, ["hotel", "flight"], "legs are booked in the order requested");
  assert.equal(trip.nextLeg, "hotel");
  assert.equal(trip.confirmation("hotel"), undefined);
  assert.deepEqual(trip.pullEvents(), []);
});

test("nothing of the trip can be changed from outside", () => {
  const legs: Leg[] = ["flight"];
  const trip = new Trip(ID, "Ada", legs);
  legs.push("car");
  try {
    (trip.legs as Leg[]).push("hotel");
  } catch {
    // a frozen array is fine too
  }
  assert.deepEqual(trip.legs, ["flight"]);
  assert.deepEqual(Object.keys(trip), [], "a trip should have no public fields");
  for (const name of ["id", "traveller", "status", "legs", "nextLeg"] as const) {
    assert.equal(Reflect.set(trip, name, trip[name]), false, `${name} can be assigned`);
  }
});

test("reserving the last leg confirms the trip once", () => {
  const trip = newTrip("flight", "car");
  trip.reserved("flight", "FL-1");
  assert.equal(trip.nextLeg, "car");
  assert.deepEqual(trip.pullEvents(), [], "nothing happened yet for the outside world");
  trip.reserved("car", "CR-7");
  assert.equal(trip.status, "confirmed");
  assert.equal(trip.confirmation("car"), "CR-7");
  assert.equal(trip.nextLeg, undefined);
  assert.deepEqual(trip.pullEvents(), [{ type: "TripConfirmed", tripId: "t-1" }]);
  assert.deepEqual(trip.pullEvents(), [], "pulled events are forgotten");
});

test("only the next leg can be reserved, and a refusal changes nothing", () => {
  const trip = newTrip("flight", "hotel", "car");
  assert.throws(() => trip.reserved("hotel", "HT-1"), { message: "expected flight, got hotel" });
  assert.throws(() => trip.reserved("flight", " "), RangeError);
  assert.equal(trip.confirmation("hotel"), undefined);
  assert.equal(trip.confirmation("flight"), undefined);
  assert.equal(trip.nextLeg, "flight");
  assert.equal(trip.status, "pending");
});

test("cancelling returns the reserved legs, latest first", () => {
  const trip = newTrip("flight", "hotel", "car");
  trip.reserved("flight", "FL-1");
  trip.reserved("hotel", "HT-2");
  assert.deepEqual(trip.cancel("changed plans"), ["hotel", "flight"]);
  assert.equal(trip.status, "cancelled");
  assert.equal(trip.nextLeg, undefined);
  assert.deepEqual(trip.pullEvents(), [{ type: "TripCancelled", tripId: "t-1", reason: "changed plans" }]);
});

test("only a pending trip accepts commands", () => {
  const confirmed = newTrip("car");
  confirmed.reserved("car", "CR-1");
  assert.throws(() => confirmed.cancel("too late"), { message: "trip is confirmed" });
  const cancelled = newTrip("flight");
  assert.deepEqual(cancelled.cancel("sick"), []);
  cancelled.pullEvents();
  assert.throws(() => cancelled.reserved("flight", "FL-1"), { message: "trip is cancelled" });
  assert.throws(() => cancelled.cancel("twice"), { message: "trip is cancelled" });
  assert.deepEqual(cancelled.pullEvents(), [], "a refused command records nothing");
});

test("a cancellation needs a reason", () => {
  const trip = newTrip("flight");
  assert.throws(() => trip.cancel(" "), RangeError);
  assert.equal(trip.status, "pending");
});
