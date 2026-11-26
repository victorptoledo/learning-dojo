import assert from "node:assert/strict";
import { test } from "node:test";
import { IllegalTransitionError } from "../errors.ts";
import { Order } from "../order.ts";
import { Cancelled, Created, Delivered, type OrderState, Paid, Shipped } from "../orderState.ts";
import { classBody, code } from "./support.ts";

function refused(message: string, transition: () => unknown): void {
  assert.throws(transition, (error) => error instanceof IllegalTransitionError && error.message === message, message);
}

test("every illegal transition is refused with the old message", () => {
  const created = new Order("a", 100);
  refused("cannot deliver an order that is created", () => created.deliver());

  const paid = new Order("b", 100);
  paid.pay();
  refused("cannot pay an order that is paid", () => paid.pay());
  refused("cannot deliver an order that is paid", () => paid.deliver());

  const shipped = new Order("c", 100);
  shipped.pay();
  shipped.ship("T");
  refused("cannot cancel an order that is shipped", () => shipped.cancel("late"));
  refused("cannot pay an order that is shipped", () => shipped.pay());

  const delivered = new Order("d", 100);
  delivered.pay();
  delivered.ship("T");
  delivered.deliver();
  refused("cannot ship an order that is delivered", () => delivered.ship("T2"));
  refused("cannot cancel an order that is delivered", () => delivered.cancel("x"));

  const cancelled = new Order("e", 100);
  cancelled.cancel("dup");
  refused("cannot pay an order that is cancelled", () => cancelled.pay());
  refused("cannot cancel an order that is cancelled", () => cancelled.cancel("again"));
});

test("a failed transition leaves the order as it was", () => {
  const order = new Order("f", 500);
  order.pay();
  assert.throws(() => order.ship(" "), RangeError);
  assert.throws(() => order.deliver(), IllegalTransitionError);
  assert.deepEqual(order.state(), new Paid(500));
  assert.equal(order.status(), "PAID");
});

test("states carry only their own data", () => {
  const order = new Order("g", 4200);
  assert.deepEqual(order.state(), new Created(4200));
  order.pay();
  order.ship("TRK-1");
  assert.deepEqual(order.state(), new Shipped("TRK-1"));
  order.deliver();
  assert.deepEqual(order.history(), [new Created(4200), new Paid(4200), new Shipped("TRK-1"), new Delivered("TRK-1")]);
  const history = order.history() as OrderState[];
  history.length = 0;
  assert.equal(order.history().length, 4, "history() should return a copy");
});

test("cancelling refunds only what was paid", () => {
  const unpaid = new Order("h", 700);
  unpaid.cancel("out of stock");
  assert.deepEqual(unpaid.state(), new Cancelled("out of stock", 0));
  assert.equal(unpaid.describe(), "h: cancelled (out of stock), refunded 0.00");

  const paid = new Order("i", 705);
  paid.pay();
  paid.cancel("fraud");
  assert.deepEqual(paid.state(), new Cancelled("fraud", 705));
  assert.equal(paid.describe(), "i: cancelled (fraud), refunded 7.05");
});

test("transitions work on the states alone", () => {
  const state = new Created(300).pay().ship("X").deliver();
  assert.deepEqual(state, new Delivered("X"));
  assert.ok(new Paid(1).cancel("r") instanceof Cancelled);
  refused("cannot deliver an order that is created", () => new Created(1).deliver());
  assert.equal(state.name, "delivered");
});

test("structure: the order holds a state, not a status string", () => {
  const held = Object.values(new Order("j", 100));
  const texts = held.filter((value) => typeof value === "string");
  const isState = (value: unknown) => value instanceof Created || value instanceof Paid || value instanceof Shipped || value instanceof Delivered || value instanceof Cancelled;
  const states = held.filter((value) => isState(value) || (Array.isArray(value) && value.every(isState)));
  assert.ok(
    texts.length === 1 && texts.length + states.length === held.length,
    "Order should hold its id and its states (the current one and the history), nothing else",
  );
  const order = classBody(code("order.ts"), "Order");
  assert.doesNotMatch(order, /\binstanceof\b/, "switch on the state's name instead of instanceof");
  assert.doesNotMatch(order, /[!=]==?\s*["']/, "Order should not compare status strings");
});
