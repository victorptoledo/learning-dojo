import assert from "node:assert/strict";
import { test } from "node:test";
import { createSaga } from "../travel/app.ts";
import type { TripEvent } from "../travel/domain/tripEvents.ts";
import type { SupplierCommand } from "../travel/messaging/suppliers.ts";

/** A saga wired by the composition root, and everything it sent out. */
function newApp() {
  const sent: SupplierCommand[] = [];
  const events: TripEvent[] = [];
  const dead: string[] = [];
  const saga = createSaga(
    (command) => sent.push(command),
    (event) => events.push(event),
    ({ messageId }, reason) => dead.push(`${messageId}: ${reason}`),
  );
  return { saga, sent, events, dead };
}

test("it reserves every leg in turn and confirms", () => {
  const { saga, sent, events } = newApp();
  saga.start("t1", "Ada", ["flight", "hotel"]);
  saga.handle({ messageId: "m1", tripId: "t1", leg: "flight", reserved: true, detail: "FL-9" });
  saga.handle({ messageId: "m2", tripId: "t1", leg: "hotel", reserved: true, detail: "HT-4" });
  assert.deepEqual(sent, [
    { action: "reserve", tripId: "t1", leg: "flight" },
    { action: "reserve", tripId: "t1", leg: "hotel" },
  ]);
  assert.deepEqual(events, [{ type: "TripConfirmed", tripId: "t1" }]);
});

test("a refusal releases what was reserved", () => {
  const { saga, sent, events } = newApp();
  saga.start("t2", "Grace", ["flight", "hotel", "car"]);
  saga.handle({ messageId: "m1", tripId: "t2", leg: "flight", reserved: true, detail: "FL-1" });
  saga.handle({ messageId: "m2", tripId: "t2", leg: "hotel", reserved: false, detail: "fully booked" });
  assert.deepEqual(sent.at(-1), { action: "release", tripId: "t2", leg: "flight" });
  assert.deepEqual(events, [{ type: "TripCancelled", tripId: "t2", reason: "hotel refused: fully booked" }]);
});

test("a repeated reply is ignored", () => {
  const { saga, sent, dead } = newApp();
  const flight = { messageId: "m1", tripId: "t3", leg: "flight", reserved: true, detail: "FL-2" } as const;
  saga.start("t3", "Linus", ["flight", "car"]);
  saga.handle(flight);
  saga.handle(flight);
  assert.equal(sent.length, 2, "the car is asked for once");
  assert.deepEqual(dead, []);
});
