import type { TestContext } from "node:test";
import assert from "node:assert/strict";
import { test } from "node:test";
import { createApi } from "../api.ts";
import type { Reply } from "../http.ts";
import { Idempotency } from "../idempotency.ts";
import { Gateway, KeyReused, RequestInProgress, Ticker } from "../payments.ts";
import { type Answer, serve } from "./client.ts";

const HOUR = 60 * 60 * 1000;

interface Options {
  readonly client?: string;
  readonly key?: string | null;
}

async function start(t: TestContext) {
  const gateway = new Gateway();
  const ticker = new Ticker();
  const send = await serve(t, createApi(gateway, ticker));
  const call = (path: string, body: unknown, { client = "shop-1", key = "key-1" }: Options = {}) =>
    send("POST", path, body, { "X-Api-Key": client, ...(key === null ? {} : { "Idempotency-Key": key }) });
  const pay = (amountCents = 1000, options?: Options) =>
    call("/payments", { account: "acct-1", amountCents }, options);
  return { gateway, ticker, call, pay };
}

const replayed = (answer: Answer) => answer.headers.get("Idempotent-Replayed");

function problem(answer: Answer, status: number, type: string) {
  assert.equal(answer.status, status, answer.text);
  assert.match(answer.headers.get("Content-Type") ?? "", /^application\/problem\+json/);
  assert.equal(answer.json.type, `https://api.dojo.example/problems/${type}`);
  return answer;
}

const reply = (status: number) => async (): Promise<Reply> => ({ status, body: {} });

test("a retry with the same key replays the first answer without charging again", async (t) => {
  const { gateway, pay } = await start(t);
  const first = await pay(2500);
  assert.equal(first.status, 201);
  assert.equal(replayed(first), null);
  const again = await pay(2500);
  assert.equal(again.status, 201);
  assert.equal(replayed(again), "true");
  assert.equal(first.headers.get("Location"), "/payments/pay_1");
  assert.equal(again.headers.get("Location"), "/payments/pay_1");
  assert.deepEqual(again.json, first.json);
  assert.equal(gateway.charges, 1);
});

test("the first answer is not marked after it was replayed", async () => {
  const idempotency = new Idempotency(new Ticker());
  const run = () =>
    idempotency.execute("shop", "key", "POST /x", {}, async () => ({ status: 201, headers: { Location: "/x/1" } }));
  const first = await run();
  const again = await run();
  assert.deepEqual(first.headers, { Location: "/x/1" });
  assert.deepEqual(again.headers, { Location: "/x/1", "Idempotent-Replayed": "true" });
});

test("the same request written differently is still the same request", async (t) => {
  const { gateway, call } = await start(t);
  assert.equal((await call("/payments", '{"account": "a", "amountCents": 700}')).status, 201);
  const again = await call("/payments", '{ "amountCents":700,\n  "account":"a" }');
  assert.equal(again.status, 201);
  assert.equal(replayed(again), "true");
  assert.equal(gateway.charges, 1);
});

test("the same key with a different body is a 422", async (t) => {
  const { gateway, pay } = await start(t);
  await pay(1000);
  problem(await pay(9000), 422, "idempotency-key-reused");
  assert.equal(gateway.charges, 1);
});

test("the same key on another operation is a 422 too", async () => {
  const idempotency = new Idempotency(new Ticker());
  await idempotency.execute("shop", "key", "POST /payments", { a: 1 }, reply(201));
  await assert.rejects(() => idempotency.execute("shop", "key", "POST /refunds", { a: 1 }, reply(201)), KeyReused);
});

test("keys belong to one client", async (t) => {
  const { gateway, pay } = await start(t);
  const a = await pay(1000, { client: "shop-1" });
  const b = await pay(1000, { client: "shop-2" });
  assert.equal(replayed(b), null);
  assert.notEqual(a.json.id, b.json.id);
  assert.equal(gateway.charges, 2);
});

test("a missing or blank key is a 400 and charges nothing", async (t) => {
  const { gateway, pay } = await start(t);
  for (const key of [null, "", "  "]) {
    problem(await pay(1000, { key }), 400, "idempotency-key-missing");
  }
  assert.equal(gateway.charges, 0);
});

test("a decline is an answer too, and is replayed without a second charge", async (t) => {
  const { gateway, pay } = await start(t);
  problem(await pay(1013), 402, "card-declined");
  assert.equal(replayed(problem(await pay(1013), 402, "card-declined")), "true");
  assert.equal(gateway.charges, 1);
});

test("after a 503 the same key may be retried, and charges once", async (t) => {
  const { gateway, pay } = await start(t);
  gateway.failNextCharge = true;
  assert.ok(problem(await pay(), 503, "gateway-unavailable").headers.has("Retry-After"));
  const retry = await pay();
  assert.equal(retry.status, 201);
  assert.equal(replayed(retry), null);
  assert.equal(replayed(await pay()), "true");
  assert.equal(gateway.charges, 1);
});

test("an answer of 5xx is not remembered", async () => {
  const idempotency = new Idempotency(new Ticker());
  for (const status of [502, 201]) {
    assert.equal((await idempotency.execute("shop", "key", "POST /x", {}, reply(status))).status, status);
  }
});

test("keys are remembered for 24 hours after their first use", async (t) => {
  const { gateway, ticker, pay } = await start(t);
  const first = await pay();
  ticker.advance(23 * HOUR);
  assert.equal(replayed(await pay()), "true");
  ticker.advance(HOUR);
  const later = await pay();
  assert.equal(later.status, 201);
  assert.equal(replayed(later), null);
  assert.notEqual(later.json.id, first.json.id);
  assert.equal(gateway.charges, 2);
});

test("refunds are idempotent as well", async (t) => {
  const { gateway, call } = await start(t);
  const body = { paymentId: "pay_42", amountCents: 500 };
  assert.equal((await call("/refunds", body)).status, 201);
  assert.equal(replayed(await call("/refunds", body)), "true");
  assert.equal(gateway.refunds, 1);
});

test("ten concurrent requests with one key charge exactly once", async (t) => {
  const { gateway, pay } = await start(t);
  const answers = await Promise.all(Array.from({ length: 10 }, () => pay(6100)));
  assert.ok(answers.some(({ status }) => status === 201));
  for (const { status, headers } of answers) {
    assert.ok(status === 201 || status === 409, `status ${status}`);
    assert.equal(headers.has("Retry-After"), status === 409);
  }
  assert.equal(gateway.charges, 1);
});

test("a key in progress is refused, and other keys do not wait for it", async () => {
  const idempotency = new Idempotency(new Ticker());
  const answer = await idempotency.execute("shop", "key", "POST /x", {}, async () => {
    await assert.rejects(() => idempotency.execute("shop", "key", "POST /x", {}, reply(201)), RequestInProgress);
    return idempotency.execute("shop", "other", "POST /x", {}, reply(202));
  });
  assert.equal(answer.status, 202);
});
