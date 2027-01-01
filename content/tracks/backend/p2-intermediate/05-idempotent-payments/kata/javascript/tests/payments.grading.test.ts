import type { TestContext } from "node:test";
import assert from "node:assert/strict";
import { test } from "node:test";
import type { PaymentGateway } from "../gateway.ts";
import { createApi } from "../api.ts";
import { FakeGateway } from "../gateway.ts";
import { PaymentService } from "../paymentService.ts";
import { PaymentStore } from "../paymentStore.ts";
import { type Answer, serve } from "./client.ts";

/** Sends payments to an API with this gateway and an empty store. */
async function start(t: TestContext, gateway: PaymentGateway) {
  const send = await serve(t, createApi(new PaymentService(gateway, new PaymentStore())));
  return (key: string | null, amountCents = 2500, account = "acct-1") =>
    send("POST", "/payments", { account, amountCents }, key === null ? {} : { "Idempotency-Key": key });
}

const replayed = (answer: Answer) => answer.headers.get("Idempotent-Replayed");

test("a first request charges once and creates the payment", async (t) => {
  const gateway = new FakeGateway();
  const pay = await start(t, gateway);
  const answer = await pay("key-first");
  assert.equal(answer.status, 201);
  assert.equal(replayed(answer), "false");
  const { id, amountCents, chargeId } = answer.json;
  assert.ok(answer.headers.get("Location")?.endsWith(`/payments/${id}`));
  assert.deepEqual([amountCents, chargeId], [2500, "ch_1"]);
  assert.equal(gateway.charges, 1);
});

test("a retry with the same key replays without charging again", async (t) => {
  const gateway = new FakeGateway();
  const pay = await start(t, gateway);
  const first = await pay("key-retry");
  const second = await pay("key-retry");
  assert.equal(second.status, 201);
  assert.equal(replayed(second), "true");
  assert.deepEqual(second.json, first.json);
  assert.equal(gateway.charges, 1, "the retry must not charge");
});

test("reusing a key for another request is a 422", async (t) => {
  const gateway = new FakeGateway();
  const pay = await start(t, gateway);
  assert.equal((await pay("key-reuse", 1000)).status, 201);
  for (const reused of [await pay("key-reuse", 9999), await pay("key-reuse", 1000, "acct-2")]) {
    assert.equal(reused.status, 422);
    assert.equal(reused.json.detail, "this Idempotency-Key was used for a different request");
  }
  assert.equal(gateway.charges, 1);
});

test("different keys are different payments", async (t) => {
  const gateway = new FakeGateway();
  const pay = await start(t, gateway);
  assert.notEqual((await pay("key-a")).json.id, (await pay("key-b")).json.id);
  assert.equal(gateway.charges, 2);
});

test("a declined charge is a 402, and replays as a 402 without charging", async (t) => {
  const gateway = new FakeGateway();
  const pay = await start(t, gateway);
  for (let i = 0; i < 2; i++) {
    const declined = await pay("key-declined", 1013);
    assert.equal(declined.status, 402);
    assert.equal(declined.json.detail, "card declined for acct-1");
  }
  assert.equal(gateway.charges, 1);
});

test("the key is required and the body validated", async (t) => {
  const gateway = new FakeGateway();
  const pay = await start(t, gateway);
  assert.equal((await pay(null)).status, 400);
  assert.equal((await pay(" ")).status, 400);
  assert.equal((await pay("key-invalid", 100, " ")).status, 400);
  assert.equal((await pay("key-invalid", -5)).status, 400);
  assert.equal(gateway.charges, 0);
});

test("while the first request runs, a repeat is a 409 and another request a 422", async (t) => {
  const started = Promise.withResolvers<void>();
  const charge = Promise.withResolvers<string>();
  const pay = await start(t, {
    charge() {
      started.resolve();
      return charge.promise;
    },
  });
  const first = pay("key-slow");
  await started.promise;
  const repeats = Promise.all([pay("key-slow"), pay("key-slow", 9999)]);
  // A repeat that waits for the gateway must not block the test forever.
  const timeout = setTimeout(() => charge.resolve("ch_late"), 1000);
  const statuses = (await repeats).map(({ status }) => status);
  clearTimeout(timeout);
  charge.resolve("ch_late");
  assert.deepEqual(statuses, [409, 422]);
  assert.equal((await first).status, 201);
  assert.equal(replayed(await pay("key-slow")), "true");
});

test("concurrent requests with one key charge exactly once", async (t) => {
  const gateway = new FakeGateway();
  const pay = await start(t, gateway);
  const answers = await Promise.all(Array.from({ length: 10 }, () => pay("key-race")));
  const statuses = answers.map(({ status }) => status);
  assert.equal(gateway.charges, 1, `statuses: ${statuses}`);
  assert.ok(statuses.every((status) => status === 201 || status === 409), `statuses: ${statuses}`);
  assert.ok(statuses.includes(201));
  assert.equal(replayed(await pay("key-race")), "true");
});
