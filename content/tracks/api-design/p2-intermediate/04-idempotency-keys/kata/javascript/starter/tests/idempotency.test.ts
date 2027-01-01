import assert from "node:assert/strict";
import { test } from "node:test";
import { createApi } from "../api.ts";
import { Gateway, Ticker } from "../payments.ts";
import { serve } from "./client.ts";

const payment = { account: "acct-1", amountCents: 1000 };

test("a payment with a key is created", async (t) => {
  const send = await serve(t, createApi(new Gateway(), new Ticker()));
  const headers = { "X-Api-Key": "shop-1", "Idempotency-Key": "visible-1" };
  assert.equal((await send("POST", "/payments", payment, headers)).status, 201);
});

test("a payment without a key is refused", async (t) => {
  const send = await serve(t, createApi(new Gateway(), new Ticker()));
  assert.equal((await send("POST", "/payments", payment, { "X-Api-Key": "shop-1" })).status, 400);
});
