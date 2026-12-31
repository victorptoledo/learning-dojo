import assert from "node:assert/strict";
import { test } from "node:test";
import type { DomainEvent } from "../orders/events.ts";
import { customerId, orderId } from "../orders/ids.ts";
import { Money } from "../orders/money.ts";
import { Order } from "../orders/order.ts";
import { OrderRepository } from "../orders/orderRepository.ts";
import { OrderService } from "../orders/orderService.ts";

const eur = (cents: number) => new Money(cents, "EUR");
const newOrder = () => new Order(orderId("o-1"), customerId("c-1"), "EUR");

test("an empty draft totals zero", () => {
  const order = newOrder();
  assert.deepEqual(order.total, eur(0));
  assert.equal(order.status, "draft");
  assert.deepEqual([order.id, order.customerId], ["o-1", "c-1"]);
  assert.deepEqual(order.pullEvents(), []);
});

test("the same sku adds up, at the same price only", () => {
  const order = newOrder();
  order.addLine("pen", 2, eur(150));
  order.addLine("pen", 3, eur(150));
  assert.throws(() => order.addLine("pen", 1, eur(160)), { name: "RangeError", message: "price changed for pen" });
  assert.deepEqual(order.lines, [{ sku: "pen", quantity: 5, unitPrice: eur(150) }]);
});

test("bad lines are refused", () => {
  const order = newOrder();
  assert.throws(() => order.addLine("pen", 0, eur(150)), RangeError);
  assert.throws(() => order.addLine("pen", 1, new Money(150, "USD")), RangeError);
  assert.deepEqual(order.lines, []);
});

test("at most ten skus", () => {
  const order = newOrder();
  for (let i = 0; i < 10; i++) order.addLine(`sku-${i}`, 1, eur(100));
  assert.throws(() => order.addLine("sku-10", 1, eur(100)), { message: "an order has at most 10 lines" });
  order.addLine("sku-3", 1, eur(100));
  assert.equal(order.lines.length, 10);
  assert.deepEqual(order.total, eur(1100));
});

test("the total limit is kept, and a refusal changes nothing", () => {
  const order = newOrder();
  order.addLine("car", 1, eur(999_000));
  order.addLine("pen", 10, eur(100));
  const before = order.lines;
  assert.throws(() => order.addLine("pen", 1, eur(100)), { message: "order total above limit" });
  assert.throws(() => order.addLine("ink", 1, eur(1)), { message: "order total above limit" });
  assert.deepEqual(order.lines, before);
  assert.deepEqual(order.total, eur(1_000_000));
});

test("removing lines", () => {
  const order = newOrder();
  order.addLine("pen", 1, eur(100));
  order.addLine("ink", 1, eur(300));
  order.removeLine("pen");
  assert.deepEqual(order.lines, [{ sku: "ink", quantity: 1, unitPrice: eur(300) }]);
  assert.throws(() => order.removeLine("pen"), RangeError);
});

test("submitting records the total and freezes the order", () => {
  const order = newOrder();
  assert.throws(() => order.submit(), { message: "an empty order cannot be submitted" });
  order.addLine("pen", 2, eur(100));
  order.submit();
  assert.deepEqual(order.pullEvents(), [
    { type: "OrderSubmitted", orderId: "o-1", customerId: "c-1", total: eur(200) },
  ]);
  assert.deepEqual(order.pullEvents(), []);
  const refusal = { message: "order is submitted" };
  assert.throws(() => order.addLine("ink", 1, eur(1)), refusal);
  assert.throws(() => order.removeLine("pen"), refusal);
  assert.throws(() => order.submit(), refusal);
  assert.deepEqual(order.lines, [{ sku: "pen", quantity: 2, unitPrice: eur(100) }]);
  assert.equal(order.status, "submitted");
});

test("cancelling once, from draft or submitted", () => {
  const order = newOrder();
  order.addLine("pen", 1, eur(100));
  order.submit();
  order.cancel("changed my mind");
  assert.equal(order.status, "cancelled");
  assert.deepEqual(order.pullEvents(), [
    { type: "OrderSubmitted", orderId: "o-1", customerId: "c-1", total: eur(100) },
    { type: "OrderCancelled", orderId: "o-1", reason: "changed my mind" },
  ]);
  assert.throws(() => order.cancel("again"), { message: "order is cancelled" });
  assert.deepEqual(order.pullEvents(), []);
  const draft = newOrder();
  draft.cancel("never mind");
  assert.equal(draft.status, "cancelled");
});

test("the service loads, calls, saves and publishes", () => {
  const orders = new OrderRepository();
  const published: DomainEvent[] = [];
  const service = new OrderService(orders, (event) => published.push(event));
  const id = service.create("o-9", "c-7", "EUR");
  service.addLine(id, "pen", 3, eur(100));
  service.submit(id);
  service.cancel(id, "late");
  assert.deepEqual(published, [
    { type: "OrderSubmitted", orderId: "o-9", customerId: "c-7", total: eur(300) },
    { type: "OrderCancelled", orderId: "o-9", reason: "late" },
  ]);
  assert.equal(orders.find(id)?.status, "cancelled");
  assert.throws(() => service.submit(orderId("nope")), RangeError);
});
