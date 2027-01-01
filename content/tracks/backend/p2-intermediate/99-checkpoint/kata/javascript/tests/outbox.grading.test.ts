import type { TestContext } from "node:test";
import assert from "node:assert/strict";
import { test } from "node:test";
import { createApi } from "../api.ts";
import { FakeBroker } from "../broker.ts";
import { Database } from "../database.ts";
import { OrderService } from "../orderService.ts";
import { MAX_ATTEMPTS, isDead } from "../orders.ts";
import { OutboxRelay } from "../outboxRelay.ts";
import { ShippingConsumer } from "../shippingConsumer.ts";
import { serve } from "./client.ts";

const NOW = new Date("2026-11-14T10:00:00Z");

/** An empty database and broker, and everything that uses them. */
async function start(t: TestContext) {
  const db = new Database();
  const broker = new FakeBroker();
  const send = await serve(t, createApi(new OrderService(db)));
  const post = (customer: string, totalCents = 100) => send("POST", "/orders", { customer, totalCents });
  return {
    broker,
    relay: new OutboxRelay(db, broker, () => NOW),
    shipping: new ShippingConsumer(db),
    post,
    async place(customer: string, totalCents = 100): Promise<number> {
      const { status, text, json } = await post(customer, totalCents);
      assert.equal(status, 201, text);
      return json.id;
    },
    orders: () => db.transaction((tables) => tables.orders()),
    events: () => db.transaction((tables) => tables.events()),
    shipments: () => db.transaction((tables) => tables.shipments()),
    publishedOrders: () => broker.published.map(({ payload }): number => JSON.parse(payload).orderId),
  };
}

test("placing an order writes an outbox event and publishes nothing yet", async (t) => {
  const { broker, place, events } = await start(t);
  const id = await place("ada", 500);
  const [event, ...others] = await events();
  assert.equal(others.length, 0);
  assert.equal(event?.type, "OrderPlaced");
  assert.equal(event.payload, `{"orderId":${id},"customer":"ada","totalCents":500}`);
  assert.equal(event.publishedAt, null);
  assert.equal(broker.published.length, 0, "publishing is the relay's job, after the commit");
});

test("the payload is valid JSON for any customer", async (t) => {
  const { place, events } = await start(t);
  await place('Ada "the first"');
  assert.equal(JSON.parse((await events())[0]?.payload ?? "{}").customer, 'Ada "the first"');
});

test("a failed order leaves neither the order nor its event", async (t) => {
  const { post, orders, events } = await start(t);
  const refused = await post("blocked");
  assert.equal(refused.status, 422);
  assert.equal(refused.json.detail, "orders from blocked are refused");
  assert.deepEqual([await orders(), await events()], [[], []]);
});

test("orders are validated", async (t) => {
  const { post, orders } = await start(t);
  assert.equal((await post(" ")).status, 400);
  assert.equal((await post("ada", 0)).status, 400);
  assert.deepEqual(await orders(), []);
});

test("the relay publishes pending events in order and marks them", async (t) => {
  const { broker, relay, place, events, publishedOrders } = await start(t);
  const ids = [await place("a"), await place("b"), await place("c")];
  assert.deepEqual(await relay.publishPending(2), { published: 2, failed: false });
  assert.deepEqual(await relay.publishPending(10), { published: 1, failed: false });
  assert.deepEqual(await relay.publishPending(10), { published: 0, failed: false });
  assert.deepEqual(publishedOrders(), ids);
  const saved = await events();
  assert.deepEqual(saved.map(({ publishedAt }) => publishedAt), [NOW, NOW, NOW]);
  assert.deepEqual(broker.published.map(({ eventId }) => eventId), saved.map(({ eventId }) => eventId));
});

test("a broker failure stops the run, keeps the order and retries later", async (t) => {
  const { broker, relay, place, events, publishedOrders } = await start(t);
  const ids = [await place("x"), await place("y")];
  broker.failuresLeft = 1;
  assert.deepEqual(await relay.publishPending(10), { published: 0, failed: true });
  assert.equal((await events())[0]?.attempts, 1);
  assert.equal(broker.published.length, 0, "the second event must not overtake the first");
  assert.deepEqual(await relay.publishPending(10), { published: 2, failed: false });
  assert.deepEqual(publishedOrders(), ids);
});

test("an event that keeps failing is parked as dead", async (t) => {
  const { broker, relay, place, events, publishedOrders } = await start(t);
  await place("poison");
  const next = await place("next");
  broker.failuresLeft = MAX_ATTEMPTS;
  for (let i = 0; i < MAX_ATTEMPTS; i++) assert.ok((await relay.publishPending(10)).failed);
  assert.deepEqual((await events()).map(isDead), [true, false]);
  assert.deepEqual(await relay.publishPending(10), { published: 1, failed: false });
  assert.deepEqual(publishedOrders(), [next], "the queue moves on past the dead event");
});

test("the consumer ships each order once, even if the event comes twice", async (t) => {
  const { broker, relay, shipping, place, shipments } = await start(t);
  const id = await place("dup");
  await relay.publishPending(10);
  const [message] = broker.published;
  assert.ok(message);
  const { eventId, type, payload } = message;
  assert.equal(await shipping.handle(eventId, type, payload), true);
  assert.equal(await shipping.handle(eventId, type, payload), false);
  assert.deepEqual(await shipments(), [id]);
});

test("other events are ignored, and a bad payload is not marked as processed", async (t) => {
  const { shipping, shipments } = await start(t);
  assert.equal(await shipping.handle("e-1", "OrderCancelled", '{"orderId":7}'), false);
  await assert.rejects(async () => shipping.handle("e-1", "OrderPlaced", "{}"));
  assert.deepEqual(await shipments(), []);
  assert.equal(await shipping.handle("e-1", "OrderPlaced", '{"orderId":7}'), true);
  assert.deepEqual(await shipments(), [7]);
});

test("concurrent duplicate deliveries still ship once", async (t) => {
  const { shipping, shipments } = await start(t);
  const deliver = () => shipping.handle("e-race", "OrderPlaced", '{"orderId":9}');
  const processed = await Promise.all(Array.from({ length: 40 }, deliver));
  assert.equal(processed.filter(Boolean).length, 1);
  assert.deepEqual(await shipments(), [9]);
});
