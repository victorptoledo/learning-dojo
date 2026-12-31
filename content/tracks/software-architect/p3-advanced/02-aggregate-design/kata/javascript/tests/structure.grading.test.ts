import assert from "node:assert/strict";
import { test } from "node:test";
import { customerId, orderId } from "../orders/ids.ts";
import { Money } from "../orders/money.ts";
import { Order } from "../orders/order.ts";
import type { OrderLine } from "../orders/orderLine.ts";

function newOrder(): Order {
  const order = new Order(orderId("o-1"), customerId("c-1"), "EUR");
  order.addLine("pen", 1, new Money(100, "EUR"));
  return order;
}

test("structure: nothing public on an order can be assigned", () => {
  const order = newOrder();
  assert.deepEqual(Object.keys(order), [], "an order should have no public fields");
  for (const name of ["id", "customerId", "currency", "status", "lines", "total"] as const) {
    assert.equal(Reflect.set(order, name, order[name]), false, `${name} can be assigned`);
  }
});

test("structure: lines cannot be used to change the order", () => {
  const order = newOrder();
  try {
    (order.lines as OrderLine[]).push({ sku: "free", quantity: 1, unitPrice: new Money(0, "EUR") });
  } catch {
    // a frozen array is fine too
  }
  assert.deepEqual(
    order.lines.map(({ sku }) => sku),
    ["pen"],
  );
});

test("value objects validate themselves", () => {
  for (const make of [
    () => new Money(-1, "EUR"),
    () => new Money(1.5, "EUR"),
    () => new Money(1, "EURO"),
    () => orderId(" "),
    () => customerId(""),
    () => new Money(1, "EUR").plus(new Money(1, "USD")),
    () => new Order(orderId("o-1"), customerId("c-1"), "euros"),
  ]) {
    assert.throws(make, RangeError);
  }
});

test("money adds and multiplies", () => {
  assert.deepEqual(new Money(3, "EUR").plus(new Money(4, "EUR")), new Money(7, "EUR"));
  assert.deepEqual(new Money(3, "EUR").times(4), new Money(12, "EUR"));
  assert.deepEqual(Money.zero("BRL"), new Money(0, "BRL"));
});
