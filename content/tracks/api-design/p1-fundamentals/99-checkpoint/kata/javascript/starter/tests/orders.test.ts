import assert from "node:assert/strict";
import { test } from "node:test";
import { createApi } from "../api.ts";
import { type Order, OrderStore } from "../orders.ts";
import { serve } from "./client.ts";

test("the first page has ten orders by id", async (t) => {
  const send = await serve(t, createApi(new OrderStore()));
  const { status, json } = await send("GET", "/orders");
  assert.equal(status, 200);
  assert.deepEqual(
    json.items.map((order: Order) => order.id),
    [1, 2, 3, 4, 5, 6, 7, 8, 9, 10],
  );
  assert.equal(json.page, 1);
  assert.equal(json.size, 10);
});

test("an unknown order is a 404 problem", async (t) => {
  const send = await serve(t, createApi(new OrderStore()));
  const answer = await send("GET", "/orders/999999");
  assert.equal(answer.status, 404);
  assert.equal(answer.headers.get("Content-Type"), "application/problem+json");
});
