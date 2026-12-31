import assert from "node:assert/strict";
import { test } from "node:test";
import type { TestContext } from "node:test";
import { createApi } from "../api.ts";
import { type Product, ProductStore } from "../catalog.ts";
import { serve } from "./client.ts";

const RAKE = { name: "Rake", category: "garden", priceCents: 999 };
const start = (t: TestContext) => serve(t, createApi(new ProductStore()));

test("the collection lists every product by id", async (t) => {
  const { status, json } = await (await start(t))("GET", "/products");
  assert.equal(status, 200);
  assert.deepEqual(
    json.map((product: Product) => [product.id, product.name]),
    [
      [1, "Kettle"],
      [2, "Toaster"],
      [3, "Desk lamp"],
    ],
  );
});

test("the collection is filtered with a query parameter", async (t) => {
  const send = await start(t);
  const kitchen = await send("GET", "/products?category=kitchen");
  assert.equal(kitchen.status, 200);
  assert.deepEqual(
    kitchen.json.map((product: Product) => product.name),
    ["Kettle", "Toaster"],
  );
  const nothing = await send("GET", "/products?category=no-such-category");
  assert.equal(nothing.status, 200);
  assert.deepEqual(nothing.json, []);
});

test("one product is read by its id", async (t) => {
  const { status, json } = await (await start(t))("GET", "/products/3");
  assert.equal(status, 200);
  assert.deepEqual(json, { id: 3, name: "Desk lamp", category: "lighting", priceCents: 1999 });
});

test("an unknown product is 404, not 200 with an error flag", async (t) => {
  assert.equal((await (await start(t))("GET", "/products/987654")).status, 404);
});

test("creating answers 201 with the Location of the new resource", async (t) => {
  const send = await start(t);
  const created = await send("POST", "/products", RAKE);
  assert.equal(created.status, 201);
  assert.deepEqual(created.json, { id: 4, ...RAKE });
  const location = created.headers.get("Location") ?? "";
  assert.match(location, /^http:\/\/.*\/products\/4$/, "the Location is the absolute URL of the new product");
  assert.deepEqual((await send("GET", location)).json, { id: 4, ...RAKE });
});

test("invalid input is 400 and stores nothing", async (t) => {
  const send = await start(t);
  for (const body of [
    { ...RAKE, name: "" },
    { ...RAKE, category: "  " },
    { ...RAKE, priceCents: -1 },
    { name: "Rake", category: "garden" },
    {},
  ]) {
    assert.equal((await send("POST", "/products", body)).status, 400, JSON.stringify(body));
  }
  assert.equal((await send("GET", "/products")).json.length, 3);
});

test("PUT replaces the whole product", async (t) => {
  const send = await start(t);
  const replacement = { name: "Whistling kettle", category: "tea", priceCents: 1799 };
  const answer = await send("PUT", "/products/1", replacement);
  assert.equal(answer.status, 200);
  assert.deepEqual(answer.json, { id: 1, ...replacement });
  assert.equal((await send("GET", "/products/1")).json.name, "Whistling kettle");
});

test("PUT is a full replacement, so a missing field is 400", async (t) => {
  const send = await start(t);
  assert.equal((await send("PUT", "/products/1", { name: "Whistling kettle" })).status, 400);
  assert.equal((await send("GET", "/products/1")).json.name, "Kettle");
});

test("PUT on an unknown product is 404 and creates nothing", async (t) => {
  const send = await start(t);
  assert.equal((await send("PUT", "/products/987654", RAKE)).status, 404);
  assert.equal((await send("GET", "/products/987654")).status, 404);
});

test("DELETE answers 204 and the product is gone", async (t) => {
  const send = await start(t);
  const deleted = await send("DELETE", "/products/2");
  assert.equal(deleted.status, 204);
  assert.equal(deleted.text, "");
  assert.equal((await send("GET", "/products/2")).status, 404);
  assert.equal((await send("DELETE", "/products/2")).status, 404);
});

test("a method the collection does not support is 405", async (t) => {
  assert.equal((await (await start(t))("DELETE", "/products")).status, 405);
});

test("the RPC-style endpoints are gone", async (t) => {
  const send = await start(t);
  for (const path of ["/getProducts", "/createProduct", "/deleteProduct"]) {
    assert.equal((await send("POST", path, RAKE)).status, 404, path);
  }
});
