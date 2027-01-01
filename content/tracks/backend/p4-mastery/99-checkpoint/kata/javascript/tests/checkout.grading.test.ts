import assert from "node:assert/strict";
import { test } from "node:test";
import { createApi } from "../api.ts";
import { CheckoutSaga } from "../checkoutSaga.ts";
import { FlagStore, SAGA_CHECKOUT } from "../flags.ts";
import { LegacyCheckout } from "../legacyCheckout.ts";
import type { CheckoutRequest } from "../models.ts";
import { OrderBackfill } from "../orderBackfill.ts";
import { Orders } from "../orders.ts";
import { Rollout } from "../rollout.ts";
import { type Saga, SagaStore } from "../sagas.ts";
import { Crash, FakeInventory, FakePayments, FakeShipping } from "../services.ts";
import { serve } from "./client.ts";

/** Empty tables, fresh fake services and the flag off. */
function openShop() {
  const orders = new Orders();
  const sagas = new SagaStore();
  const inventory = new FakeInventory();
  const payments = new FakePayments();
  const shipping = new FakeShipping();
  const flags = new FlagStore();
  const rollout = new Rollout(flags);
  const saga = new CheckoutSaga(orders, sagas, inventory, payments, shipping);
  const legacy = new LegacyCheckout(orders);
  return {
    orders,
    sagas,
    inventory,
    payments,
    shipping,
    flags,
    rollout,
    saga,
    legacy,
    api: createApi(rollout, saga, legacy, orders),
    onlySaga(): Saga {
      const [first, ...others] = sagas.all();
      assert.ok(first && others.length === 0, "one saga for each checkout");
      return first;
    },
    oldRow: (customerName: string, customer: string | null = null) =>
      orders.add(checkout(), customerName, customer, "CONFIRMED"),
  };
}

function checkout({ sku = "BOOK", quantity = 1, address = "1 Main St" } = {}): CheckoutRequest {
  return { customerName: "Ada Lovelace", sku, quantity, totalCents: 2500 * quantity, address };
}

// The saga

test("a checkout reserves, charges, ships and confirms", async () => {
  const shop = openShop();
  const result = await shop.saga.start(checkout({ quantity: 3 }));
  assert.deepEqual([result.status, result.reason, result.path], ["CONFIRMED", null, "saga"]);
  const { id, step, orderId } = shop.onlySaga();
  assert.deepEqual([step, orderId], ["DONE", result.orderId]);
  assert.equal(shop.inventory.stock.get("BOOK"), 97);
  assert.equal(shop.payments.capturedCents, 7500);
  assert.deepEqual([...shop.shipping.scheduled], [[id, "1 Main St"]], "the key is the id of the saga");
  const order = shop.orders.find(result.orderId);
  assert.equal(order?.status, "CONFIRMED");
  assert.deepEqual([order?.customerName, order?.customer], ["Ada Lovelace", "Ada Lovelace"]);
});

test("out of stock cancels without charging", async () => {
  const shop = openShop();
  const result = await shop.saga.start(checkout({ sku: "LAMP", quantity: 3 }));
  assert.deepEqual([result.status, result.reason], ["CANCELLED", "out of stock"]);
  assert.equal(shop.payments.calls, 0);
  assert.equal(shop.inventory.stock.get("LAMP"), 2);
  assert.equal(shop.onlySaga().step, "COMPENSATED");
  assert.equal(shop.orders.find(result.orderId)?.reason, "out of stock");
});

test("a declined card releases the stock", async () => {
  const shop = openShop();
  shop.payments.declineNext = true;
  const result = await shop.saga.start(checkout({ sku: "LAMP", quantity: 2 }));
  assert.deepEqual([result.status, result.reason], ["CANCELLED", "card declined"]);
  assert.equal(shop.inventory.stock.get("LAMP"), 2);
  assert.equal(shop.inventory.reservations.size, 0);
  assert.equal(shop.payments.capturedCents, 0);
  assert.equal(shop.orders.find(result.orderId)?.status, "CANCELLED");
});

test("an undeliverable address refunds and releases", async () => {
  const shop = openShop();
  const result = await shop.saga.start(checkout({ address: "7 Coral Way, Atlantis" }));
  assert.deepEqual([result.status, result.reason], ["CANCELLED", "undeliverable"]);
  const saga = shop.onlySaga();
  assert.deepEqual([...shop.payments.refunded], [saga.id]);
  assert.equal(shop.inventory.stock.get("BOOK"), 100);
  assert.equal(shop.shipping.scheduled.size, 0);
  assert.equal(saga.failedAt, "SHIPPING");
});

test("a crash after the charge resumes without charging twice", async () => {
  const shop = openShop();
  shop.payments.crashAfterNextCharge = true;
  await assert.rejects(shop.saga.start(checkout()), Crash);
  const { step, orderId } = shop.onlySaga();
  assert.equal(step, "CHARGING", "each step is saved on its own");
  assert.equal(shop.orders.find(orderId)?.status, "PENDING");

  assert.equal(await shop.saga.resumeStuck(), 1);
  assert.equal(shop.payments.calls, 2, "the charge is sent again with the same key");
  assert.equal(shop.payments.capturedCents, 2500, "and the payment service charges once");
  assert.equal(shop.inventory.stock.get("BOOK"), 99);
  assert.equal(shop.shipping.scheduled.size, 1);
  assert.equal(shop.orders.find(orderId)?.status, "CONFIRMED");
  assert.equal(shop.onlySaga().step, "DONE");
  assert.equal(await shop.saga.resumeStuck(), 0, "a finished saga is not stuck");
});

test("a crash while compensating is finished by the next run", async () => {
  const shop = openShop();
  shop.inventory.crashOnNextRelease = true;
  await assert.rejects(shop.saga.start(checkout({ quantity: 4, address: "Atlantis" })), Crash);
  const { step, reason, orderId } = shop.onlySaga();
  assert.deepEqual([step, reason], ["COMPENSATING", "undeliverable"]);

  assert.equal(await shop.saga.resumeStuck(), 1);
  assert.equal(shop.inventory.stock.get("BOOK"), 100, "the stock comes back exactly once");
  assert.equal(shop.payments.capturedCents, 0);
  const order = shop.orders.find(orderId);
  assert.deepEqual([order?.status, order?.reason], ["CANCELLED", "undeliverable"]);
  assert.equal(shop.onlySaga().step, "COMPENSATED");
});

test("resuming a finished saga only reports it", async () => {
  const shop = openShop();
  const first = await shop.saga.start(checkout());
  assert.deepEqual(await shop.saga.resume(shop.onlySaga().id), first);
  assert.equal(shop.payments.calls, 1);
  assert.equal(shop.inventory.stock.get("BOOK"), 99);
});

// Expand and contract

test("the monolith writes both columns too", () => {
  const shop = openShop();
  const result = shop.legacy.checkout(checkout());
  assert.equal(result.path, "legacy");
  const order = shop.orders.find(result.orderId);
  assert.deepEqual([order?.customerName, order?.customer], ["Ada Lovelace", "Ada Lovelace"]);
});

test("the backfill copies old rows in batches and never overwrites", () => {
  const shop = openShop();
  const backfill = new OrderBackfill(shop.orders);
  const names = [1, 2, 3, 4, 5].map((i) => `Customer ${i}`);
  const old = names.slice(0, 3).map((name) => shop.oldRow(name));
  const both = shop.oldRow("Old Name", "New Name");
  old.push(...names.slice(3).map((name) => shop.oldRow(name)));
  const customers = () => old.map((id) => shop.orders.find(id)?.customer);

  assert.equal(backfill.remaining(), 5);
  assert.equal(backfill.runBatch(2), 2);
  assert.deepEqual(customers(), ["Customer 1", "Customer 2", null, null, null], "lowest ids first");
  assert.equal(backfill.remaining(), 3);
  assert.deepEqual([backfill.runBatch(2), backfill.runBatch(2), backfill.runBatch(2)], [2, 1, 0]);
  assert.equal(backfill.remaining(), 0);
  assert.deepEqual(customers(), names);
  assert.equal(shop.orders.find(both)?.customer, "New Name");
});

test("reads prefer the new column and fall back to the old one", async (t) => {
  const shop = openShop();
  const send = await serve(t, shop.api);
  const notYet = shop.oldRow("Grace Hopper");
  const both = shop.oldRow("Old Name", "New Name");
  const view = { id: notYet, customer: "Grace Hopper", status: "CONFIRMED", reason: null };
  assert.deepEqual((await send("GET", `/orders/${notYet}`)).json, view);
  assert.equal((await send("GET", `/orders/${both}`)).json.customer, "New Name");
  assert.equal((await send("GET", "/orders/999999")).status, 404);
});

// Feature flags

test("the bucket of a user decides", () => {
  const { flags, rollout } = openShop();
  const buckets = { ada: 4, bob: 44, carol: 91, josé: 0, 李雷: 66 };
  for (const [user, bucket] of Object.entries(buckets)) {
    flags.set("new-search", bucket);
    assert.equal(rollout.enabled("new-search", user), false, `${user} at ${bucket}%`);
    flags.set("new-search", bucket + 1);
    assert.equal(rollout.enabled("new-search", user), true, `${user} at ${bucket + 1}%`);
  }
});

test("raising the percentage only adds users", () => {
  const { flags, rollout } = openShop();
  const users = Array.from({ length: 1000 }, (_, i) => `user-${i}`);
  const enabled = () => new Set(users.filter((user) => rollout.enabled("new-search", user)));
  flags.set("new-search", 25);
  const quarter = enabled();
  assert.deepEqual(enabled(), quarter, "the same user gets the same answer");
  flags.set("new-search", 50);
  const half = enabled();
  assert.deepEqual([quarter.size, half.size], [271, 533]);
  assert.ok(quarter.isSubsetOf(half));
});

test("the allow list, the kill switch and an unknown flag", () => {
  const { flags, rollout } = openShop();
  flags.set("beta", 0, ["ada"]);
  assert.equal(rollout.enabled("beta", "ada"), true);
  assert.equal(rollout.enabled("beta", "bob"), false);
  flags.set("beta", 100);
  assert.equal(rollout.enabled("beta", "bob"), true);
  flags.set("beta", 0);
  for (let i = 0; i < 200; i++) assert.equal(rollout.enabled("beta", `user-${i}`), false);
  assert.equal(rollout.enabled("no-such-flag", "ada"), false);
});

// The endpoint

test("the endpoint routes by flag and reports a cancelled checkout", async (t) => {
  const shop = openShop();
  shop.flags.set(SAGA_CHECKOUT, 0, ["ada"]);
  const send = await serve(t, shop.api);
  const post = (user: string, changes: object = {}) =>
    send("POST", "/checkout", { ...checkout(), ...changes }, user === "" ? {} : { "X-User": user });

  const cancelled = await post("ada", { sku: "LAMP", quantity: 5 });
  assert.equal(cancelled.status, 422);
  const { orderId } = cancelled.json;
  assert.deepEqual(cancelled.json, { orderId, status: "CANCELLED", reason: "out of stock", path: "saga" });
  assert.equal((await send("GET", `/orders/${orderId}`)).json.reason, "out of stock");

  const confirmed = await post("bob");
  assert.deepEqual([confirmed.status, confirmed.json.path], [201, "legacy"]);
  assert.equal(shop.sagas.all().length, 1, "only the user in the rollout went through the saga");

  assert.equal((await post("bob", { quantity: 0 })).status, 400);
  assert.equal((await post("ada", { address: " " })).status, 400);
  assert.equal((await post("")).status, 400);
});
