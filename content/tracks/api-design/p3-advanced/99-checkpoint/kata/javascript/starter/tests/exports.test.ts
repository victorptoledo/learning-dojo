import type { TestContext } from "node:test";
import assert from "node:assert/strict";
import { test } from "node:test";
import { createApi } from "../api.ts";
import { BackgroundJobs, Exporter, Partners, Ticker, WebhookSender } from "../services.ts";
import { serve } from "./client.ts";

/** A few of the rules, to start from. They fail until the API follows the README. */
async function start(t: TestContext) {
  const ticker = new Ticker();
  const partners = new Partners();
  const services = { ticker, partners, jobs: new BackgroundJobs(ticker), exporter: new Exporter(), sender: new WebhookSender() };
  return { partners, send: await serve(t, createApi(services)) };
}

test("an export runs in the background", async (t) => {
  const { partners, send } = await start(t);
  const { apiKey } = partners.register("acme-test", "exports:read", "exports:write");
  const headers = { Authorization: `Bearer ${apiKey}` };
  const answer = await send("POST", "/exports", { dataset: "orders", format: "csv" }, headers);
  assert.equal(answer.status, 202);
  assert.ok(answer.headers.has("Location"));
  assert.equal(answer.json.status, "RUNNING");
});

test("no key is 401", async (t) => {
  const { send } = await start(t);
  const answer = await send("GET", "/exports/exp_1");
  assert.equal(answer.status, 401);
  assert.ok(answer.headers.has("WWW-Authenticate"));
});
