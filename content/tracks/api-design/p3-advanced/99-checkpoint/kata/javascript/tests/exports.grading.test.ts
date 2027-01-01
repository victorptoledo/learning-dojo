import type { TestContext } from "node:test";
import assert from "node:assert/strict";
import { test } from "node:test";
import { createHmac } from "node:crypto";
import { createApi } from "../api.ts";
import { BackgroundJobs, type Delivery, Exporter, Partners, Ticker, WebhookSender } from "../services.ts";
import { type Answer, serve } from "./client.ts";

const ORDERS = { dataset: "orders", format: "csv" };
const INVOICES = { dataset: "invoices", format: "ndjson" };
const MISSING = "/exports/exp_0";
const HOUR = 60 * 60 * 1000;

async function start(t: TestContext) {
  const ticker = new Ticker();
  const jobs = new BackgroundJobs(ticker);
  const partners = new Partners();
  const exporter = new Exporter();
  const sender = new WebhookSender();
  const send = await serve(t, createApi({ ticker, jobs, partners, exporter, sender }));

  const partner = (id: string, ...scopes: string[]) => {
    const { apiKey, webhookSecret } = partners.register(id, ...(scopes.length > 0 ? scopes : ["exports:read", "exports:write"]));
    const headers = { Authorization: `Bearer ${apiKey}` };
    const post = (body: object = ORDERS) => send("POST", "/exports", body, headers);
    return {
      id,
      apiKey,
      webhookSecret,
      get: (path: string) => send("GET", path, undefined, headers),
      post,
      started: async (body?: object): Promise<string> => {
        const answer = await post(body);
        assert.equal(answer.status, 202, answer.text);
        return answer.json.id;
      },
      deliveries: () => sender.deliveriesTo(id),
    };
  };
  const after = async (milliseconds: number) => {
    ticker.advance(milliseconds);
    await jobs.runDue();
  };
  return { ticker, jobs, exporter, sender, send, partner, after, acme: partner("acme-test") };
}

function problem(answer: Answer, status: number, kind: string): Answer {
  assert.equal(answer.status, status, answer.text);
  assert.match(answer.headers.get("Content-Type") ?? "", /^application\/problem\+json/);
  assert.equal(answer.json.type, `https://api.dojo.example/problems/${kind}`);
  assert.equal(answer.json.status, status);
  return answer;
}

// Who is calling

test("a key in the query string is refused, even a valid one", async (t) => {
  const { send, acme } = await start(t);
  problem(await send("POST", `/exports?apiKey=${acme.apiKey}`, ORDERS), 400, "key-in-query");
  problem(await acme.get(`/exports/exp_1?apiKey=${acme.apiKey}`), 400, "key-in-query");
});

test("a missing, malformed or unknown key is 401 with a Bearer challenge", async (t) => {
  const { send } = await start(t);
  for (const headers of [
    undefined,
    { Authorization: "Basic YWRtaW46YWRtaW4=" },
    { Authorization: "Bearer dk_test_not_a_key" },
  ]) {
    for (const answer of [
      await send("GET", "/exports/exp_1", undefined, headers),
      await send("POST", "/exports", ORDERS, headers),
    ]) {
      problem(answer, 401, "unauthorized");
      assert.equal(answer.headers.get("WWW-Authenticate"), 'Bearer error="invalid_token"');
      assert.equal(answer.headers.get("RateLimit"), null);
    }
  }
});

test("a key without the scope is 403 naming the scope", async (t) => {
  const { partner } = await start(t);
  const writing = problem(await partner("reader", "exports:read").post(), 403, "insufficient-scope");
  const challenge = 'Bearer error="insufficient_scope", scope="exports:write"';
  assert.equal(writing.headers.get("WWW-Authenticate"), challenge);
  const reading = problem(await partner("writer", "exports:write").get("/exports/exp_1"), 403, "insufficient-scope");
  assert.match(reading.headers.get("WWW-Authenticate") ?? "", /scope="exports:read"/);
});

// Long-running operations

test("an export is accepted at once and runs in the background", async (t) => {
  const { jobs, exporter, acme } = await start(t);
  const accepted = await acme.post();
  assert.equal(accepted.status, 202, accepted.text);
  const running = accepted.json;
  const path = `/exports/${running.id}`;
  assert.deepEqual(running, { id: running.id, ...ORDERS, status: "RUNNING" });
  assert.ok(accepted.headers.get("Location")?.endsWith(path));
  assert.equal(accepted.headers.get("Retry-After"), "5");
  assert.equal(exporter.runs, 0, "the export must not run inside the request");

  const polled = await acme.get(path);
  assert.equal(polled.status, 200);
  assert.deepEqual(polled.json, running);
  assert.equal(polled.headers.get("Retry-After"), "5");

  await jobs.runDue();
  assert.equal(exporter.runs, 1);
  const done = await acme.get(path);
  const resultUrl = `https://files.dojo.example/exports/${running.id}.csv`;
  assert.deepEqual(done.json, { ...running, status: "SUCCEEDED", resultUrl });
  assert.equal(done.headers.get("Retry-After"), null);
});

test("a failed export says why, as a problem", async (t) => {
  const { jobs, acme } = await start(t);
  const id = await acme.started(INVOICES);
  await jobs.runDue();
  const answer = await acme.get(`/exports/${id}`);
  assert.equal(answer.status, 200);
  assert.deepEqual(answer.json, {
    id,
    ...INVOICES,
    status: "FAILED",
    error: {
      type: "https://api.dojo.example/problems/export-failed",
      title: "Export failed",
      detail: "the invoices warehouse is offline",
    },
  });
});

test("an invalid request is a 400 problem and starts nothing", async (t) => {
  const { jobs, exporter, acme } = await start(t);
  for (const body of [{ ...ORDERS, format: "xlsx" }, { ...ORDERS, dataset: "users" }, { dataset: "orders" }]) {
    const answer = await acme.post(body);
    assert.equal(answer.status, 400, JSON.stringify(body));
    assert.match(answer.headers.get("Content-Type") ?? "", /^application\/problem\+json/);
    assert.ok(answer.headers.has("RateLimit"), "every answer tells the budget");
  }
  await jobs.runDue();
  assert.equal(exporter.runs, 0);
  assert.deepEqual(acme.deliveries(), []);
});

test("another partner's export is as unknown as a missing one", async (t) => {
  const { partner, acme } = await start(t);
  const other = partner("other");
  const path = `/exports/${await acme.started()}`;
  for (const answer of [await other.get(path), await other.get("/exports/exp_999999")]) {
    problem(answer, 404, "export-not-found");
    assert.equal(answer.json.title, "Export not found");
    assert.ok(!("dataset" in answer.json));
  }
  assert.equal((await acme.get(path)).status, 200);
});

// Rate limiting

function budget(answer: Answer): string | null {
  assert.equal(answer.headers.get("RateLimit-Policy"), '"default";q=10;w=10');
  return answer.headers.get("RateLimit");
}

test("every answer tells the client its budget, and a burst ends in 429", async (t) => {
  const { ticker, acme } = await start(t);
  for (let used = 1; used <= 10; used++) {
    const answer = problem(await acme.get(MISSING), 404, "export-not-found");
    assert.equal(budget(answer), `"default";r=${10 - used};t=${used}`);
  }
  const refused = problem(await acme.get(MISSING), 429, "rate-limited");
  assert.equal(refused.headers.get("Retry-After"), "1");
  assert.equal(budget(refused), '"default";r=0;t=10');

  ticker.advance(1000);
  assert.equal(budget(problem(await acme.get(MISSING), 404, "export-not-found")), '"default";r=0;t=10');
  problem(await acme.get(MISSING), 429, "rate-limited");

  ticker.advance(3500);
  assert.equal(budget(await acme.get(MISSING)), '"default";r=2;t=8');
});

test("the Retry-After of a 429 is the time until the next token", async (t) => {
  const { ticker, acme } = await start(t);
  for (let i = 0; i < 10; i++) await acme.get(MISSING);
  ticker.advance(200);
  assert.equal(problem(await acme.get(MISSING), 429, "rate-limited").headers.get("Retry-After"), "1");
  ticker.advance(10_000);
  assert.equal(budget(await acme.get(MISSING)), '"default";r=9;t=1');
});

test("each partner has its own bucket, and it is checked before the scope", async (t) => {
  const { partner } = await start(t);
  const busy = partner("busy", "exports:read");
  for (let i = 0; i < 10; i++) await busy.get(MISSING);
  problem(await busy.get(MISSING), 429, "rate-limited");
  problem(await busy.post(), 429, "rate-limited");
  const fresh = partner("fresh", "exports:read");
  assert.equal(budget(problem(await fresh.post(), 403, "insufficient-scope")), '"default";r=9;t=1');
  assert.equal(budget(await fresh.get(MISSING)), '"default";r=8;t=2');
});

// Webhooks

const header = ({ headers }: Delivery, name: string) =>
  Object.entries(headers).find(([key]) => key.toLowerCase() === name)?.[1] ?? "";

/** The event of a delivery, after checking its headers and its signature. */
function eventOf(webhookSecret: string, delivery: Delivery) {
  const event = JSON.parse(delivery.body);
  const id = header(delivery, "webhook-id");
  assert.match(header(delivery, "content-type"), /^application\/json/);
  assert.ok(id);
  assert.equal(id, event.id, "webhook-id is the event id");
  const key = Buffer.from(webhookSecret.slice("whsec_".length), "base64");
  const content = `${id}.${header(delivery, "webhook-timestamp")}.${delivery.body}`;
  const signature = createHmac("sha256", key).update(content).digest("base64");
  assert.equal(header(delivery, "webhook-signature"), `v1,${signature}`);
  return event;
}

const seconds = (ticker: Ticker) => ticker.now().getTime() / 1000;

test("a finished export is announced by a signed webhook", async (t) => {
  const { ticker, acme, after } = await start(t);
  const exportId = await acme.started();
  assert.deepEqual(acme.deliveries(), [], "nothing is sent before the export finishes");
  await after(90_000);
  const [delivery, ...more] = acme.deliveries();
  assert.ok(delivery);
  assert.deepEqual(more, []);
  const event = eventOf(acme.webhookSecret, delivery);
  assert.equal(header(delivery, "webhook-timestamp"), String(seconds(ticker)));
  assert.equal(event.type, "export.succeeded");
  assert.match(event.createdAt, /Z$/);
  assert.equal(Date.parse(event.createdAt), ticker.now().getTime());
  const resultUrl = `https://files.dojo.example/exports/${exportId}.csv`;
  assert.deepEqual(event.data, { exportId, status: "SUCCEEDED", resultUrl });
});

test("a failed export is announced too", async (t) => {
  const { jobs, acme } = await start(t);
  const exportId = await acme.started(INVOICES);
  await jobs.runDue();
  const [delivery] = acme.deliveries();
  assert.ok(delivery);
  const event = eventOf(acme.webhookSecret, delivery);
  assert.equal(event.type, "export.failed");
  assert.equal(event.data.exportId, exportId);
  assert.equal(event.data.status, "FAILED");
});

test("every event has its own id", async (t) => {
  const { jobs, acme } = await start(t);
  await acme.started();
  await acme.started({ dataset: "customers", format: "ndjson" });
  await jobs.runDue();
  const ids = acme.deliveries().map((delivery) => eventOf(acme.webhookSecret, delivery).id);
  assert.equal(ids.length, 2);
  assert.equal(new Set(ids).size, 2);
});

test("a failed delivery is retried after 10, then 20 seconds, with the same id", async (t) => {
  const { ticker, jobs, sender, acme, after } = await start(t);
  sender.failNext(acme.id, 2);
  await acme.started();
  const first = seconds(ticker);
  await jobs.runDue();
  for (const [wait, deliveries] of [
    [9000, 1],
    [1000, 2],
    [19_000, 2],
    [1000, 3],
    [HOUR, 3],
  ] as const) {
    await after(wait);
    assert.equal(acme.deliveries().length, deliveries);
  }
  const sent = acme.deliveries();
  assert.equal(new Set(sent.map(({ body }) => body)).size, 1, "a retry sends the same event");
  sent.forEach((delivery) => eventOf(acme.webhookSecret, delivery));
  const timestamps = sent.map((delivery) => Number(header(delivery, "webhook-timestamp")));
  assert.deepEqual(timestamps, [first, first + 10, first + 30]);
});

test("delivery gives up after five attempts", async (t) => {
  const { jobs, sender, acme, after } = await start(t);
  sender.failNext(acme.id, 1000);
  await acme.started();
  await jobs.runDue();
  for (const [wait, attempts] of [
    [10_000, 2],
    [20_000, 3],
    [40_000, 4],
    [80_000, 5],
    [6 * HOUR, 5],
  ] as const) {
    await after(wait);
    assert.equal(acme.deliveries().length, attempts);
  }
});
