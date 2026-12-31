import assert from "node:assert/strict";
import { test } from "node:test";
import { createApi } from "../api.ts";
import { ProductStore } from "../catalog.ts";
import { serve } from "./client.ts";

test("one product is a resource of its own", async (t) => {
  const send = await serve(t, createApi(new ProductStore()));
  const answer = await send("GET", "/products/1");
  assert.equal(answer.status, 200);
  assert.equal(answer.json.name, "Kettle");
});

test("creating a product answers 201", async (t) => {
  const send = await serve(t, createApi(new ProductStore()));
  const teapot = { name: "Teapot", category: "kitchen", priceCents: 1599 };
  assert.equal((await send("POST", "/products", teapot)).status, 201);
});
