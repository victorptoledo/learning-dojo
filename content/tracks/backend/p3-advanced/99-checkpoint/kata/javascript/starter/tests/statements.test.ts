import assert from "node:assert/strict";
import { test } from "node:test";
import { Database } from "../database.ts";
import type { EntryView } from "../models.ts";
import { FakeRates } from "../rateProvider.ts";
import { build } from "../wiring.ts";
import { serve } from "./client.ts";

const ada = { "X-User": "ada" };

test("the owner reads their account", async (t) => {
  const database = new Database();
  const id = database.addAccount("ada", "Main", "USD", 12345);
  const send = await serve(t, build(database, new FakeRates()));
  const { status, json } = await send("GET", `/accounts/${id}`, undefined, ada);
  assert.equal(status, 200);
  assert.equal(json.nickname, "Main");
  assert.equal(json.balanceCents, 12345);
});

test("someone else gets a 404", async (t) => {
  const database = new Database();
  const id = database.addAccount("bob", "Savings", "USD", 100);
  const send = await serve(t, build(database, new FakeRates()));
  assert.equal((await send("GET", `/accounts/${id}`, undefined, ada)).status, 404);
});

test("the statement is newest first", async (t) => {
  const database = new Database();
  const id = database.addAccount("ada", "Main", "USD", 0);
  database.addEntry(id, "2026-11-01", "Salary", 300000);
  database.addEntry(id, "2026-11-03", "Coffee", -450);
  const send = await serve(t, build(database, new FakeRates()));
  const { json } = await send("GET", `/accounts/${id}/entries`, undefined, ada);
  assert.deepEqual(json.map((entry: EntryView) => entry.description), ["Coffee", "Salary"]);
});
