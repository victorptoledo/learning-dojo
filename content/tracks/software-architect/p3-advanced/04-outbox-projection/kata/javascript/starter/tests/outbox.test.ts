import assert from "node:assert/strict";
import { test } from "node:test";
import { Database } from "../events/database.ts";
import { OrderService } from "../events/orderService.ts";
import { OrderSummaryProjection } from "../events/orderSummaryProjection.ts";
import { OutboxRelay } from "../events/outboxRelay.ts";

test("a placed order reaches the read model through the relay", () => {
  const db = new Database();
  const projection = new OrderSummaryProjection();
  const published: string[] = [];
  const relay = new OutboxRelay(db, {
    publish(event) {
      published.push(event.id);
      projection.apply(event);
    },
  });
  new OrderService(db).place("o-1", "ada", 2500);
  assert.deepEqual(published, []);
  assert.equal(relay.relay(), 1);
  assert.deepEqual(projection.summary("ada"), { customerId: "ada", openOrders: 1, openAmountCents: 2500 });
});
