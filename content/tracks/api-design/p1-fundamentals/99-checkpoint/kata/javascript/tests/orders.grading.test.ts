import type { TestContext } from "node:test";
import assert from "node:assert/strict";
import { test } from "node:test";
import { createApi } from "../api.ts";
import { type Order, OrderStore } from "../orders.ts";
import { type Answer, serve } from "./client.ts";

const TYPE = "https://api.dojo.example/problems/";

async function start(t: TestContext) {
  const send = await serve(t, createApi(new OrderStore()));
  const ids = async (query: string) => {
    const answer = await send("GET", `/orders?${query}`);
    assert.equal(answer.status, 200, answer.text);
    return answer.json.items.map((order: Order) => order.id);
  };
  /** rel -> the query parameters of its URL. */
  const links = async (query: string) => {
    const header = (await send("GET", `/orders?${query}`)).headers.get("Link") ?? "";
    const pairs = [...header.matchAll(/<([^>]+)>;\s*rel="(\w+)"/g)];
    return Object.fromEntries(
      pairs.map(([, url = "", rel = ""]) => [rel, Object.fromEntries(new URL(url).searchParams)]),
    );
  };
  return { send, ids, links };
}

function problem(answer: Answer, status: number, type: string) {
  assert.equal(answer.status, status, answer.text);
  assert.match(answer.headers.get("Content-Type") ?? "", /^application\/problem\+json/);
  assert.equal(answer.json.status, status);
  assert.equal(answer.json.type, TYPE + type);
  return answer.json;
}

test("the default page is page 1 of 10 by id, with totals", async (t) => {
  const { send } = await start(t);
  const { items, ...page } = (await send("GET", "/orders")).json;
  assert.deepEqual(
    items.map((order: Order) => order.id),
    [1, 2, 3, 4, 5, 6, 7, 8, 9, 10],
  );
  assert.deepEqual(page, { page: 1, size: 10, totalItems: 30, totalPages: 3 });
});

test("the collection is filtered by status and customer", async (t) => {
  const { send, ids } = await start(t);
  const { items, totalItems, totalPages } = (await send("GET", "/orders?status=SHIPPED")).json;
  assert.ok(items.every((order: Order) => order.status === "SHIPPED"));
  assert.deepEqual([totalItems, totalPages], [8, 1]);
  assert.deepEqual(await ids("status=SHIPPED&customer=cust-1"), [6, 18, 30]);
  assert.deepEqual(await ids("customer=nobody"), []);
});

test("sort descending with a minus, and page through the result", async (t) => {
  const { ids } = await start(t);
  const query = "status=SHIPPED&sort=-createdAt&size=3";
  assert.deepEqual(await ids(query), [2, 10, 18]);
  assert.deepEqual(await ids(`${query}&page=2`), [26, 6, 14]);
  assert.deepEqual(await ids(`${query}&page=3`), [22, 30]);
});

test("sort by several fields in order", async (t) => {
  const { ids } = await start(t);
  assert.deepEqual(await ids("status=SHIPPED&sort=totalCents,-id"), [30, 10, 26, 6, 22, 2, 18, 14]);
});

test("ties are broken by ascending id, even when descending", async (t) => {
  const { ids } = await start(t);
  assert.deepEqual(await ids("status=SHIPPED&sort=-totalCents"), [14, 18, 2, 22, 6, 26, 10, 30]);
});

test("a page past the end is an empty page, not an error", async (t) => {
  const { send } = await start(t);
  const answer = await send("GET", "/orders?status=SHIPPED&size=5&page=7");
  assert.equal(answer.status, 200);
  assert.deepEqual(answer.json, { items: [], page: 7, size: 5, totalItems: 8, totalPages: 2 });
});

test("the links point to the neighbours and keep the filters", async (t) => {
  const { links } = await start(t);
  const kept = { status: "PAID", size: "3" };
  assert.deepEqual(await links("status=PAID&size=3&page=2"), {
    first: { ...kept, page: "1" },
    prev: { ...kept, page: "1" },
    next: { ...kept, page: "3" },
    last: { ...kept, page: "3" },
  });
});

test("the last page has no next link, and the first no prev", async (t) => {
  const { links } = await start(t);
  assert.deepEqual(Object.keys(await links("status=PAID&size=3&page=3")).sort(), ["first", "last", "prev"]);
  const first = await links("status=PAID&size=3");
  assert.deepEqual(Object.keys(first).sort(), ["first", "last", "next"]);
  assert.equal(first["next"]?.["page"], "2");
});

test("bad query parameters are 400 problems naming the parameter", async (t) => {
  const { send } = await start(t);
  for (const [query, parameter] of [
    ["sort=price", "sort"],
    ["sort=-secret", "sort"],
    ["size=101", "size"],
    ["size=0", "size"],
    ["page=0", "page"],
    ["status=LOST", "status"],
  ]) {
    const body = problem(await send("GET", `/orders?${query}`), 400, "invalid-parameter");
    assert.equal(body.title, "Invalid query parameter");
    assert.equal(body.parameter, parameter);
  }
  assert.equal((await send("GET", "/orders?page=two")).status, 400, "a page that is not a number");
});

test("one order, and a missing one", async (t) => {
  const { send } = await start(t);
  const { id, customer, totalCents } = (await send("GET", "/orders/7")).json;
  assert.deepEqual([id, customer, totalCents], [7, "cust-2", 2000]);
  const body = problem(await send("GET", "/orders/999999"), 404, "order-not-found");
  assert.equal(body.title, "Order not found");
  assert.equal(body.detail, "order 999999 does not exist");
  assert.equal(body.instance, "/orders/999999");
});

test("placing an order is 201 with a Location", async (t) => {
  const { send } = await start(t);
  const placed = await send("POST", "/orders", { customer: "cust-9", totalCents: 4200 });
  assert.equal(placed.status, 201);
  assert.match(placed.headers.get("Location") ?? "", /\/orders\/31$/);
  assert.equal(placed.json.status, "PENDING");
  assert.equal((await send("GET", "/orders/31")).json.customer, "cust-9");
});

test("an invalid order is a 400 validation problem", async (t) => {
  const { send } = await start(t);
  const body = problem(await send("POST", "/orders", { customer: " ", totalCents: 0 }), 400, "validation-error");
  assert.equal(body.title, "Invalid request");
  assert.equal(body.detail, "the request has 2 invalid fields");
  assert.deepEqual(
    body.errors.map((error: { pointer: string }) => error.pointer),
    ["#/customer", "#/totalCents"],
  );
});

test("cancelling is a state change on its own resource and can be repeated", async (t) => {
  const { send } = await start(t);
  for (let i = 0; i < 2; i++) {
    const answer = await send("POST", "/orders/1/cancellation");
    assert.equal(answer.status, 200);
    assert.equal(answer.json.status, "CANCELLED");
  }
  assert.equal((await send("GET", "/orders/1")).json.status, "CANCELLED");
});

test("a shipped order cannot be cancelled", async (t) => {
  const { send } = await start(t);
  const body = problem(await send("POST", "/orders/2/cancellation"), 409, "order-not-cancellable");
  assert.equal(body.title, "Order cannot be cancelled");
  assert.equal(body.detail, "order 2 is SHIPPED and can no longer be cancelled");
  assert.equal((await send("GET", "/orders/2")).json.status, "SHIPPED");
});
