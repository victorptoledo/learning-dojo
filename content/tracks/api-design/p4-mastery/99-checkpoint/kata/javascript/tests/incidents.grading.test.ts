import type { TestContext } from "node:test";
import assert from "node:assert/strict";
import { test } from "node:test";
import { createApi } from "../api.ts";
import { InvoiceStore, PaymentGateway, Tenants, Ticker } from "../billing.ts";
import { type Answer, serve } from "./client.ts";

async function start(t: TestContext) {
  const tenants = new Tenants();
  const ticker = new Ticker();
  const store = new InvoiceStore(ticker);
  const gateway = new PaymentGateway();
  const send = await serve(t, createApi(tenants, store, gateway));

  const tenant = (id: string) => {
    const headers = { Authorization: `Bearer ${tenants.register(id)}` };
    return {
      invoice: (amountCents = 1000) =>
        store.add(id, { customer: `Customer of ${id}`, amountCents, currency: "EUR", dueDate: "2026-09-30" }).id,
      get: (path: string) => send("GET", path, undefined, headers),
      create: (changes: object = {}) =>
        send(
          "POST",
          "/invoices",
          { customer: "Ada Ltd", amountCents: 1990, currency: "EUR", dueDate: "2026-12-31", ...changes },
          headers,
        ),
      pay: (invoiceId: number, amountCents = 1000, key: string | null = "key-1") =>
        send(
          "POST",
          `/invoices/${invoiceId}/payments`,
          { amountCents },
          key === null ? headers : { ...headers, "Idempotency-Key": key },
        ),
    };
  };
  return { ticker, store, gateway, send, tenant, acme: tenant("acme") };
}

function problem(answer: Answer, status: number, kind: string): Answer {
  assert.equal(answer.status, status, answer.text);
  assert.match(answer.headers.get("Content-Type") ?? "", /^application\/problem\+json/);
  assert.equal(answer.json.type, `https://api.dojo.example/problems/${kind}`);
  assert.equal(answer.json.status, status);
  return answer;
}

const ids = (answer: Answer): number[] => answer.json.data.map(({ id }: { id: number }) => id);
const times = <T>(count: number, make: () => T): T[] => Array.from({ length: count }, make);

test("INC-1: an invoice is back in the v1 shape", async (t) => {
  const { ticker, acme } = await start(t);
  ticker.advance((200 * 24 * 60 + 5) * 60 * 1000); // winter time in Lisbon
  const id = acme.invoice(12_345);
  assert.deepEqual((await acme.get(`/invoices/${id}`)).json, {
    id,
    customer: "Customer of acme",
    amountCents: 12345,
    currency: "EUR",
    status: "OPEN",
    dueDate: "2026-09-30",
    issuedAt: "2026-12-18T09:05:00Z",
  });
});

for (const cents of [1, 29, 1005, 99_999_999_999]) {
  test(`INC-1: ${cents} cents survive without rounding`, async (t) => {
    const { store, acme } = await start(t);
    const answer = await acme.create({ amountCents: cents });
    assert.equal(answer.status, 201, answer.text);
    const { id, amountCents, dueDate } = answer.json;
    assert.ok(answer.headers.get("Location")?.endsWith(`/invoices/${id}`));
    assert.deepEqual([amountCents, dueDate], [cents, "2026-12-31"]);
    assert.equal(store.find(id)?.amountCents, cents);
  });
}

test("INC-1: an invalid invoice is a 400 problem", async (t) => {
  const { acme } = await start(t);
  for (const changes of [
    { amountCents: undefined, amount: 12.3 },
    { amountCents: 12.5 },
    { amountCents: "1990" },
    { amountCents: 2 ** 53 },
    { amountCents: 0 },
    { customer: " " },
    { currency: "euro" },
    { dueDate: undefined },
    { dueDate: "2026-02-30" },
  ]) {
    const answer = await acme.create(changes);
    assert.equal(answer.status, 400, JSON.stringify(changes));
    assert.match(answer.headers.get("Content-Type") ?? "", /^application\/problem\+json/);
  }
});

test("INC-2: the list has a default page size and a next link", async (t) => {
  const { acme } = await start(t);
  const expected = times(120, acme.invoice);
  const first = await acme.get("/invoices");
  assert.deepEqual(ids(first), expected.slice(0, 50));
  const { nextCursor } = first.json;
  assert.equal(typeof nextCursor, "string");
  assert.doesNotMatch(nextCursor, /^\d+$/, "the cursor is opaque, not a plain id or offset");
  const [, next = ""] = /^<(.*)>; rel="next"$/.exec(first.headers.get("Link") ?? "") ?? [];
  assert.ok(next.endsWith(`cursor=${nextCursor}`), `Link: ${next}`);
  assert.deepEqual(ids(await acme.get(next)), expected.slice(50, 100));
  const everything = await acme.get("/invoices?limit=200");
  assert.equal(everything.json.data.length, 120);
  assert.equal(everything.json.nextCursor, null);
  assert.equal(everything.headers.get("Link"), null);
});

test("INC-2: the page size is bounded", async (t) => {
  const { acme } = await start(t);
  for (const limit of ["0", "201", "100000", "-5", "many", "2.5"]) {
    problem(await acme.get(`/invoices?limit=${limit}`), 400, "invalid-parameter");
  }
  assert.equal((await acme.get("/invoices?limit=1")).status, 200);
});

test("INC-2: cursors walk every invoice once while new ones arrive", async (t) => {
  const { acme } = await start(t);
  const expected = times(95, acme.invoice);
  const seen: number[] = [];
  let path = "/invoices?limit=40";
  for (let pages = 0; pages < 20; pages++) {
    const answer = await acme.get(path);
    seen.push(...ids(answer));
    if (answer.json.nextCursor === null) break;
    path = `/invoices?limit=40&cursor=${answer.json.nextCursor}`;
    expected.push(...times(3, acme.invoice));
  }
  assert.deepEqual(seen, expected);
});

test("INC-2: a cursor from somewhere else is refused", async (t) => {
  const { acme } = await start(t);
  for (const cursor of ["not-a-cursor", "42", "djE6LTU", "%C3%A9"]) {
    problem(await acme.get(`/invoices?cursor=${cursor}`), 400, "invalid-cursor");
  }
});

test("INC-3: an unexpected error is a 500 problem that reveals nothing", async (t) => {
  const { gateway, acme } = await start(t);
  gateway.breakNext = true;
  const answer = problem(await acme.pay(acme.invoice()), 500, "internal-error");
  for (const secret of ["postgresql", "10.0.3.7", "billing_rw", "Error:", "    at ", ".ts"]) {
    assert.ok(!answer.text.includes(secret), `the 500 reveals ${secret}: ${answer.text}`);
  }
  assert.ok(answer.json.instance, "an id that support can find in the logs");
});

test("INC-4: a tenant sees and pays only its own invoices", async (t) => {
  const { gateway, tenant, acme } = await start(t);
  const other = tenant("other");
  const id = acme.invoice(4200);
  const foreign = problem(await other.get(`/invoices/${id}`), 404, "invoice-not-found");
  const missing = problem(await other.get("/invoices/999999999"), 404, "invoice-not-found");
  assert.equal(foreign.json.title, "Invoice not found");
  assert.equal(missing.json.title, "Invoice not found");
  assert.ok(!foreign.text.includes("acme"), "the 404 says nothing about the owner");
  problem(await other.pay(id, 4200), 404, "invoice-not-found");
  assert.equal(gateway.charges, 0);
  assert.equal((await acme.get(`/invoices/${id}`)).json.status, "OPEN");
  assert.deepEqual((await other.get("/invoices")).json.data, []);
});

test("INC-5: a payment needs an idempotency key", async (t) => {
  const { gateway, acme } = await start(t);
  const id = acme.invoice();
  problem(await acme.pay(id, 1000, null), 400, "idempotency-key-missing");
  problem(await acme.pay(id, 1000, " "), 400, "idempotency-key-missing");
  assert.equal(gateway.charges, 0);
});

test("INC-5: a retry with the same key replays the payment", async (t) => {
  const { gateway, acme } = await start(t);
  const invoiceId = acme.invoice(2500);
  const first = await acme.pay(invoiceId, 2500);
  assert.equal(first.status, 201, first.text);
  assert.ok(first.headers.has("Location"));
  assert.equal(first.headers.get("Idempotent-Replayed"), null);
  const payment = first.json;
  assert.ok(payment.id);
  assert.deepEqual(payment, { id: payment.id, invoiceId, amountCents: 2500, currency: "EUR", chargeId: "ch_1" });
  const again = await acme.pay(invoiceId, 2500);
  assert.equal(again.status, 201);
  assert.equal(again.headers.get("Idempotent-Replayed"), "true");
  assert.deepEqual(again.json, payment);
  assert.equal(gateway.charges, 1);
  assert.equal((await acme.get(`/invoices/${invoiceId}`)).json.status, "PAID");
});

test("INC-5: a paid invoice is not charged again, and keys are not reused", async (t) => {
  const { gateway, acme } = await start(t);
  const [id, another] = [acme.invoice(3000), acme.invoice(3000)];
  assert.equal((await acme.pay(id, 3000, "used")).status, 201);
  problem(await acme.pay(id, 3000, "new-1"), 409, "invoice-already-paid");
  problem(await acme.pay(another, 3000, "used"), 422, "idempotency-key-reused");
  problem(await acme.pay(id, 2999, "used"), 422, "idempotency-key-reused");
  problem(await acme.pay(another, 2999, "new-2"), 422, "amount-mismatch");
  assert.equal(gateway.charges, 1);
});

test("INC-5: keys belong to one tenant", async (t) => {
  const { gateway, tenant, acme } = await start(t);
  const other = tenant("other");
  assert.equal((await acme.pay(acme.invoice())).status, 201);
  const theirs = await other.pay(other.invoice());
  assert.equal(theirs.status, 201);
  assert.equal(theirs.headers.get("Idempotent-Replayed"), null);
  assert.equal(gateway.charges, 2);
});

test("INC-5: overlapping requests charge an invoice once", async (t) => {
  const { gateway, acme } = await start(t);
  const overlapping = async (keys: string[]) => {
    const id = acme.invoice();
    const answers = await Promise.all(keys.map((key) => acme.pay(id, 1000, key)));
    return answers.map(({ status }) => status).sort();
  };
  assert.deepEqual(await overlapping(["same", "same", "same", "same"]), [201, 201, 201, 201]);
  assert.equal(gateway.charges, 1);
  assert.deepEqual(await overlapping(["one", "two"]), [201, 409]);
  assert.equal(gateway.charges, 2);
});

test("INC-6: an outage is a 503 with Retry-After, and the key stays usable", async (t) => {
  const { gateway, acme } = await start(t);
  const id = acme.invoice();
  gateway.failNext = true;
  const down = problem(await acme.pay(id), 503, "payment-provider-unavailable");
  assert.equal(down.headers.get("Retry-After"), "30");
  assert.equal((await acme.get(`/invoices/${id}`)).json.status, "OPEN");
  const retry = await acme.pay(id);
  assert.equal(retry.status, 201);
  assert.equal(retry.headers.get("Idempotent-Replayed"), null);
  assert.equal(gateway.charges, 1);
});

test("INC-6: after a 500 the key stays usable too", async (t) => {
  const { gateway, acme } = await start(t);
  const id = acme.invoice();
  gateway.breakNext = true;
  assert.equal((await acme.pay(id)).status, 500);
  assert.equal((await acme.pay(id)).status, 201);
});

test("authentication still works", async (t) => {
  const { send } = await start(t);
  const answer = problem(await send("GET", "/invoices"), 401, "unauthorized");
  assert.match(answer.headers.get("WWW-Authenticate") ?? "", /^Bearer/);
});
