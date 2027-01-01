import assert from "node:assert/strict";
import { test } from "node:test";
import { createApi } from "../api.ts";
import { Database } from "../database.ts";
import { OrderService } from "../orderService.ts";
import { serve } from "./client.ts";

test("an order is placed", async (t) => {
  const send = await serve(t, createApi(new OrderService(new Database())));
  const { status, json } = await send("POST", "/orders", { customer: "visible", totalCents: 100 });
  assert.equal(status, 201);
  assert.deepEqual(json, { id: 1 });
});
