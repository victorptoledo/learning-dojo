// Characterisation tests: they pin today's behaviour, so they pass before and after the
// refactoring. Keep them green while you move the code.
import assert from "node:assert/strict";
import { test } from "node:test";
import { IllegalTransitionError } from "../errors.ts";
import { Order } from "../order.ts";

test("the happy path goes from created to delivered", () => {
  const order = new Order("o-1", 1250);
  assert.equal(order.describe(), "o-1: created");
  order.pay();
  assert.equal(order.describe(), "o-1: paid 12.50");
  order.ship("TRK-9");
  assert.equal(order.status(), "SHIPPED");
  order.deliver();
  assert.equal(order.describe(), "o-1: delivered with TRK-9");
});

test("cancelling a paid order refunds it", () => {
  const order = new Order("o-2", 990);
  order.pay();
  order.cancel("changed my mind");
  assert.equal(order.describe(), "o-2: cancelled (changed my mind), refunded 9.90");
});

test("illegal transitions are refused", () => {
  const order = new Order("o-3", 100);
  assert.throws(() => order.ship("TRK"), {
    name: "IllegalTransitionError",
    message: "cannot ship an order that is created",
  });
  assert.ok(IllegalTransitionError);
});
