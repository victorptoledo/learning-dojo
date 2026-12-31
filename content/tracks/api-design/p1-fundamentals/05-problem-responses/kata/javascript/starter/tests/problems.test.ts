import assert from "node:assert/strict";
import { test } from "node:test";
import { createApi } from "../api.ts";
import { Bank } from "../bank.ts";
import { serve } from "./client.ts";

test("an existing account is 200", async (t) => {
  const send = await serve(t, createApi(new Bank()));
  const answer = await send("GET", "/accounts/acc-1");
  assert.equal(answer.status, 200);
  assert.equal(answer.json.owner, "Ada");
});

test("an unknown account is a 404 problem", async (t) => {
  const send = await serve(t, createApi(new Bank()));
  const answer = await send("GET", "/accounts/acc-404");
  assert.equal(answer.status, 404);
  assert.equal(answer.headers.get("Content-Type"), "application/problem+json");
});
