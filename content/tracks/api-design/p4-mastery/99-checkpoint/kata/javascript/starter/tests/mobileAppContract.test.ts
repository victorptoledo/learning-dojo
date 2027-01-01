import type { TestContext } from "node:test";
import assert from "node:assert/strict";
import { test } from "node:test";
import { createApi } from "../api.ts";
import { InvoiceStore, PaymentGateway, Tenants, Ticker } from "../billing.ts";
import { serve } from "./client.ts";

/**
 * What the mobile app (and every partner integration) relies on: the contract the API had before
 * last month's refactoring. It is a consumer contract: every expectation must pass.
 */
async function start(t: TestContext) {
  const tenants = new Tenants();
  const store = new InvoiceStore(new Ticker());
  const send = await serve(t, createApi(tenants, store, new PaymentGateway()));
  return { store, send, headers: { Authorization: `Bearer ${tenants.register("mobile")}` } };
}

test("an invoice has money in cents, a due day and an issue instant in UTC", async (t) => {
  const { store, send, headers } = await start(t);
  const order = { customer: "Ada Ltd", amountCents: 12_345, currency: "EUR", dueDate: "2026-06-30" };
  const { id } = store.add("mobile", order);
  const answer = await send("GET", `/invoices/${id}`, undefined, headers);
  assert.equal(answer.status, 200);
  assert.deepEqual(answer.json, { id, ...order, status: "OPEN", issuedAt: "2026-06-01T09:00:00Z" });
});

test("an invoice is created with an amount in cents", async (t) => {
  const { send, headers } = await start(t);
  const order = { customer: "Grace Ltd", amountCents: 1990, currency: "EUR", dueDate: "2026-07-01" };
  const answer = await send("POST", "/invoices", order, headers);
  assert.equal(answer.status, 201);
  assert.ok(answer.headers.has("Location"));
  assert.equal(answer.json.amountCents, 1990);
  assert.equal(answer.json.dueDate, "2026-07-01");
});

test("the list wraps invoices in data", async (t) => {
  const { store, send, headers } = await start(t);
  store.add("mobile", { customer: "Linus Ltd", amountCents: 500, currency: "EUR", dueDate: "2026-08-01" });
  const { data } = (await send("GET", "/invoices", undefined, headers)).json;
  assert.equal(data.length, 1);
  assert.equal(data[0].customer, "Linus Ltd");
  assert.equal(data[0].amountCents, 500);
});
