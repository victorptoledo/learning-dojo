import assert from "node:assert/strict";
import { test } from "node:test";
import { Database } from "../events/database.ts";
import type { CustomerSummary, Event } from "../events/messages.ts";
import { OrderService } from "../events/orderService.ts";
import { OrderSummaryProjection } from "../events/orderSummaryProjection.ts";
import { OutboxRelay } from "../events/outboxRelay.ts";

function event(id: string, type: Event["type"], orderId: string, customerId: string, amountCents: number): Event {
  return { id, type, orderId, customerId, amountCents };
}

function summary(customerId: string, openOrders: number, openAmountCents: number): CustomerSummary {
  return { customerId, openOrders, openAmountCents };
}

test("an unknown customer has nothing open", () => {
  assert.deepEqual(new OrderSummaryProjection().summary("nobody"), summary("nobody", 0, 0));
});

test("placed and cancelled orders are counted", () => {
  const projection = new OrderSummaryProjection();
  projection.apply(event("e1", "OrderPlaced", "o-1", "ada", 100));
  projection.apply(event("e2", "OrderPlaced", "o-2", "ada", 250));
  projection.apply(event("e3", "OrderPlaced", "o-3", "bob", 900));
  projection.apply(event("e4", "OrderCancelled", "o-1", "ada", 100));
  assert.deepEqual(projection.summary("ada"), summary("ada", 1, 250));
  assert.deepEqual(projection.summary("bob"), summary("bob", 1, 900));
});

test("a redelivered event is applied once", () => {
  const projection = new OrderSummaryProjection();
  const placed = event("e1", "OrderPlaced", "o-1", "ada", 100);
  const cancelled = event("e2", "OrderCancelled", "o-1", "ada", 100);
  for (const delivery of [placed, placed]) projection.apply(delivery);
  assert.deepEqual(projection.summary("ada"), summary("ada", 1, 100));
  for (const delivery of [cancelled, cancelled, placed]) projection.apply(delivery);
  assert.deepEqual(projection.summary("ada"), summary("ada", 0, 0));
});

test("the read model survives a broker that redelivers everything", () => {
  const db = new Database();
  const projection = new OrderSummaryProjection();
  const orders = new OrderService(db);
  const relay = new OutboxRelay(db, {
    publish(delivery) {
      projection.apply(delivery);
      projection.apply(delivery);
    },
  });
  orders.place("o-1", "ada", 100);
  orders.place("o-2", "ada", 200);
  relay.relay();
  orders.cancel("o-2");
  relay.relay();
  assert.deepEqual(projection.summary("ada"), summary("ada", 1, 100));
});
