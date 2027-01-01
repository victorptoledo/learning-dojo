import assert from "node:assert/strict";
import { test } from "node:test";
import { InMemoryTrips } from "../travel/adapters/inMemoryTrips.ts";
import { TripBookingSaga } from "../travel/application/tripBookingSaga.ts";
import type { Leg } from "../travel/domain/leg.ts";
import { tripId } from "../travel/domain/tripId.ts";

/** The saga on trips the tests can look at, and everything it sent out. */
function newAgency() {
  const sent: string[] = [];
  const events: string[] = [];
  const dead: string[] = [];
  const trips = new InMemoryTrips();
  const saga = new TripBookingSaga(
    trips,
    ({ action, tripId, leg }) => sent.push(`${action} ${tripId} ${leg}`),
    (event) => events.push(event.type === "TripCancelled" ? `${event.tripId} cancelled: ${event.reason}` : `${event.tripId} confirmed`),
    ({ messageId }, reason) => dead.push(`${messageId}: ${reason}`),
  );
  const reserved = (messageId: string, leg: Leg, detail: string, trip = "t1") =>
    saga.handle({ messageId, tripId: trip, leg, reserved: true, detail });
  const refused = (messageId: string, leg: Leg, detail: string, trip = "t1") =>
    saga.handle({ messageId, tripId: trip, leg, reserved: false, detail });
  const find = (id: string) => trips.find(tripId(id));
  return { saga, sent, events, dead, reserved, refused, find };
}

/** Trip t1 has started, with every leg. */
function newTripWithAllLegs() {
  const agency = newAgency();
  agency.saga.start("t1", "Ada", ["flight", "hotel", "car"]);
  return agency;
}

test("start saves the pending trip and asks for the first leg", () => {
  const { saga, sent, events, find } = newAgency();
  assert.equal(saga.start("t1", "Ada", ["hotel", "car"]), "t1");
  assert.equal(find("t1")?.status, "pending");
  assert.deepEqual(sent, ["reserve t1 hotel"]);
  assert.deepEqual(events, []);
});

test("start refuses a trip that exists or is invalid", () => {
  const { saga, sent, find } = newAgency();
  saga.start("t1", "Ada", ["car"]);
  assert.throws(() => saga.start("t1", "Grace", ["flight"]), { name: "RangeError", message: "trip exists: t1" });
  assert.throws(() => saga.start("t2", "Grace", []), RangeError);
  assert.deepEqual(sent, ["reserve t1 car"], "a refused start sends nothing");
  assert.equal(find("t2"), undefined);
});

test("the happy path reserves in order and confirms once", () => {
  const { sent, events, reserved, find } = newTripWithAllLegs();
  reserved("m1", "flight", "FL-1");
  reserved("m2", "hotel", "HT-2");
  reserved("m3", "car", "CR-3");
  assert.deepEqual(sent, ["reserve t1 flight", "reserve t1 hotel", "reserve t1 car"]);
  assert.deepEqual(events, ["t1 confirmed"]);
  assert.equal(find("t1")?.confirmation("hotel"), "HT-2");
});

test("a refused first leg cancels without releases", () => {
  const { sent, events, refused, find } = newTripWithAllLegs();
  refused("m1", "flight", "no seats");
  assert.deepEqual(sent, ["reserve t1 flight"]);
  assert.deepEqual(events, ["t1 cancelled: flight refused: no seats"]);
  assert.equal(find("t1")?.status, "cancelled");
});

test("a refused last leg releases the others, latest first", () => {
  const { sent, events, reserved, refused } = newTripWithAllLegs();
  reserved("m1", "flight", "FL-1");
  reserved("m2", "hotel", "HT-2");
  refused("m3", "car", "no cars");
  assert.deepEqual(sent.slice(3), ["release t1 hotel", "release t1 flight"]);
  assert.deepEqual(events, ["t1 cancelled: car refused: no cars"]);
});

test("repeated replies are processed once", () => {
  const { sent, events, dead, reserved, refused } = newTripWithAllLegs();
  reserved("m1", "flight", "FL-1");
  reserved("m1", "flight", "FL-1");
  assert.deepEqual(sent, ["reserve t1 flight", "reserve t1 hotel"]);
  refused("m2", "hotel", "full");
  refused("m2", "hotel", "full");
  assert.deepEqual(sent.slice(2), ["release t1 flight"]);
  assert.equal(events.length, 1);
  assert.deepEqual(dead, [], "a duplicate is not an error");
});

test("a reply for an unknown trip is dead-lettered once", () => {
  const { sent, dead, reserved } = newAgency();
  reserved("m9", "flight", "FL-1", "ghost");
  reserved("m9", "flight", "FL-1", "ghost");
  assert.deepEqual(dead, ["m9: unknown trip"]);
  assert.deepEqual(sent, []);
});

test("a reply for the wrong leg is dead-lettered and changes nothing", () => {
  const { sent, events, dead, reserved, refused, find } = newTripWithAllLegs();
  reserved("m1", "car", "CR-1");
  refused("m2", "hotel", "full");
  assert.deepEqual(dead, ["m1: unexpected reply for car", "m2: unexpected reply for hotel"]);
  assert.deepEqual(sent, ["reserve t1 flight"]);
  assert.equal(find("t1")?.nextLeg, "flight");
  assert.deepEqual(events, []);
});

test("a reply for a confirmed trip is dead-lettered", () => {
  const { saga, sent, dead, reserved } = newAgency();
  saga.start("t1", "Ada", ["car"]);
  reserved("m1", "car", "CR-1");
  reserved("m2", "car", "CR-2");
  assert.deepEqual(dead, ["m2: trip is confirmed"]);
  assert.deepEqual(sent, ["reserve t1 car"]);
});

test("a reservation that arrives after the cancellation is released", () => {
  const { saga, sent, events, dead, reserved } = newTripWithAllLegs();
  reserved("m1", "flight", "FL-1");
  saga.cancel("t1", "changed plans");
  assert.deepEqual(sent.slice(2), ["release t1 flight"]);
  assert.deepEqual(events, ["t1 cancelled: changed plans"]);
  reserved("m2", "hotel", "HT-2");
  assert.deepEqual(sent.slice(3), ["release t1 hotel"], "otherwise the room stays booked forever");
  assert.deepEqual(dead, []);
  assert.equal(events.length, 1, "the trip is not cancelled twice");
});

test("a late refusal or an already released leg does nothing", () => {
  const { saga, sent, dead, reserved, refused } = newTripWithAllLegs();
  reserved("m1", "flight", "FL-1");
  saga.cancel("t1", "changed plans");
  const before = sent.length;
  refused("m2", "hotel", "full");
  reserved("m3", "flight", "FL-1");
  assert.equal(sent.length, before);
  assert.deepEqual(dead, []);
});

test("cancelling an unknown or confirmed trip is refused", () => {
  const { saga, sent, events, reserved } = newAgency();
  assert.throws(() => saga.cancel("nope", "x"), { name: "RangeError", message: "unknown trip nope" });
  saga.start("t1", "Ada", ["car"]);
  reserved("m1", "car", "CR-1");
  assert.throws(() => saga.cancel("t1", "too late"), { message: "trip is confirmed" });
  assert.deepEqual(sent, ["reserve t1 car"]);
  assert.equal(events.length, 1);
});

test("trips are independent", () => {
  const { saga, events, reserved, refused, find } = newAgency();
  saga.start("a", "Ada", ["flight", "car"]);
  saga.start("b", "Bob", ["flight", "car"]);
  reserved("m1", "flight", "FL-1", "a");
  refused("m2", "flight", "no seats", "b");
  reserved("m3", "car", "CR-1", "a");
  assert.equal(find("a")?.status, "confirmed");
  assert.equal(find("b")?.status, "cancelled");
  assert.deepEqual(events, ["b cancelled: flight refused: no seats", "a confirmed"]);
});
