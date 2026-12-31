import assert from "node:assert/strict";
import { test } from "node:test";
import { customerId, orderId } from "../orders/ids.ts";
import { Money } from "../orders/money.ts";
import { Order } from "../orders/order.ts";

test("a submitted order records an event and accepts no more lines", () => {
  const order = new Order(orderId("o-1"), customerId("c-1"), "EUR");
  order.addLine("pen", 2, new Money(150, "EUR"));
  order.addLine("pen", 1, new Money(150, "EUR"));
  order.submit();
  assert.deepEqual(order.total, new Money(450, "EUR"));
  assert.deepEqual(order.pullEvents(), [
    { type: "OrderSubmitted", orderId: "o-1", customerId: "c-1", total: new Money(450, "EUR") },
  ]);
  assert.throws(() => order.addLine("ink", 1, new Money(400, "EUR")), { message: "order is submitted" });
});
