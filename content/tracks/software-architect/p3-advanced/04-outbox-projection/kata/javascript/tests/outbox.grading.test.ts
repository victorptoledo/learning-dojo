import assert from "node:assert/strict";
import { test } from "node:test";
import { Database } from "../events/database.ts";
import type { Event } from "../events/messages.ts";
import { OrderService } from "../events/orderService.ts";
import { OutboxRelay } from "../events/outboxRelay.ts";

/** A database, its service and relay, and a broker the test can take down. */
function newSystem() {
  const db = new Database();
  const received: Event[] = [];
  const broker = { failsAfter: Infinity };
  const relay = new OutboxRelay(db, {
    publish(event) {
      if (received.length >= broker.failsAfter) throw new Error("broker down");
      received.push(event);
    },
  });
  return { db, received, broker, relay, orders: new OrderService(db) };
}

function placed(orderId: string, customerId: string, amountCents: number): Event {
  return { id: `evt-${orderId}-placed`, type: "OrderPlaced", orderId, customerId, amountCents };
}

test("a placed order writes the row and the message together", () => {
  const { db, orders, received } = newSystem();
  orders.place("o-1", "ada", 2500);
  assert.deepEqual([...db.orders().values()], [{ orderId: "o-1", customerId: "ada", amountCents: 2500, status: "placed" }]);
  assert.deepEqual(db.outbox(), [{ event: placed("o-1", "ada", 2500), sent: false }]);
  assert.deepEqual(received, []);
});

test("refused orders write nothing", () => {
  const { db, orders, relay, received } = newSystem();
  assert.throws(() => orders.place("o-1", "ada", 0), RangeError);
  assert.equal(db.orders().size, 0);
  assert.deepEqual(db.outbox(), []);
  orders.place("o-2", "ada", 100);
  assert.throws(() => orders.place("o-2", "bob", 100), RangeError);
  assert.equal(relay.relay(), 1);
  assert.deepEqual(received, [placed("o-2", "ada", 100)]);
});

test("cancelling writes the status and the message together", () => {
  const { db, orders } = newSystem();
  orders.place("o-1", "ada", 2500);
  orders.cancel("o-1");
  assert.equal(db.orders().get("o-1")?.status, "cancelled");
  const event = { ...placed("o-1", "ada", 2500), id: "evt-o-1-cancelled", type: "OrderCancelled" };
  assert.deepEqual(db.outbox().slice(1), [{ event, sent: false }]);
  assert.throws(() => orders.cancel("o-1"), Error);
  assert.throws(() => orders.cancel("o-9"), RangeError);
  assert.equal(db.outbox().length, 2);
});

test("the relay publishes in order and marks messages sent", () => {
  const { db, orders, relay, received } = newSystem();
  orders.place("o-1", "ada", 100);
  orders.place("o-2", "bob", 200);
  assert.equal(relay.relay(), 2);
  assert.deepEqual(received, [placed("o-1", "ada", 100), placed("o-2", "bob", 200)]);
  assert.ok(db.outbox().every(({ sent }) => sent));
  assert.equal(relay.relay(), 0);
  assert.equal(received.length, 2);
});

test("a broker that fails half way is resumed later", () => {
  const { db, orders, relay, broker, received } = newSystem();
  for (const orderId of ["o-1", "o-2", "o-3"]) orders.place(orderId, "ada", 100);
  broker.failsAfter = 1;
  assert.equal(relay.relay(), 1);
  assert.deepEqual(
    db.outbox().map(({ sent }) => sent),
    [true, false, false],
  );
  broker.failsAfter = Infinity;
  orders.place("o-4", "dee", 400);
  assert.equal(relay.relay(), 3);
  assert.deepEqual(
    received.map(({ orderId }) => orderId),
    ["o-1", "o-2", "o-3", "o-4"],
  );
});
