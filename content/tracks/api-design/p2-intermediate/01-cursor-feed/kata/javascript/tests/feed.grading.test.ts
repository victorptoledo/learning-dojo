import type { TestContext } from "node:test";
import assert from "node:assert/strict";
import { test } from "node:test";
import { createApi } from "../api.ts";
import { EventStore, type ShopEvent } from "../events.ts";
import { type Answer, serve } from "./client.ts";

type Query = Record<string, string | number>;

const idsOf = (body: { data: ShopEvent[] }) => body.data.map(({ id }) => id);

async function start(t: TestContext) {
  const store = new EventStore();
  const send = await serve(t, createApi(store));
  const get = (query: Query) =>
    send("GET", `/events?${new URLSearchParams(Object.entries(query).map(([name, value]) => [name, String(value)]))}`);
  const page = async (query: Query) => {
    const answer = await get(query);
    assert.equal(answer.status, 200, answer.text);
    return answer;
  };
  /** Every id from the first page to the last. */
  const walk = async (query: Query, between = () => {}) => {
    let body = (await page(query)).json;
    const seen = idsOf(body);
    between();
    for (let guard = 0; body.nextCursor !== null && guard < 200; guard++) {
      body = (await page({ ...query, cursor: body.nextCursor })).json;
      seen.push(...idsOf(body));
    }
    return seen;
  };
  return { store, get, page, walk };
}

/** The seeded ids, computed from how EventStore seeds them. */
function seeded(type?: string): number[] {
  const minutes = (i: number) => Math.floor(((i * 7) % 50) / 2);
  return Array.from({ length: 50 }, (_, i) => i + 1)
    .filter((i) => type === undefined || ["order.created", "order.paid", "order.shipped"][i % 3] === type)
    .sort((a, b) => minutes(b) - minutes(a) || b - a);
}

function problem(answer: Answer, type: string) {
  assert.equal(answer.status, 400, answer.text);
  assert.match(answer.headers.get("Content-Type") ?? "", /^application\/problem\+json/);
  assert.equal(answer.json.type, `https://api.dojo.example/problems/${type}`);
  return answer.json;
}

test("the feed is newest first, by time and then id", async (t) => {
  const { walk } = await start(t);
  assert.deepEqual(await walk({ limit: 100 }), seeded());
});

test("walking small pages visits every event once, in order", async (t) => {
  const { walk } = await start(t);
  assert.deepEqual(await walk({ type: "order.paid", limit: 3 }), seeded("order.paid"));
});

test("events that arrive between two pages neither repeat nor hide older ones", async (t) => {
  const { store, walk } = await start(t);
  const seen = await walk({ limit: 7 }, () => {
    store.append("order.created", "order-9001");
    store.append("order.paid", "order-9001");
    store.append("order.created", "order-9002");
  });
  assert.deepEqual(seen, seeded());
});

test("the cursor is opaque and comes with a next link", async (t) => {
  const { page } = await start(t);
  const first = await page({ type: "order.shipped", limit: 4 });
  const cursor = first.json.nextCursor;
  assert.doesNotMatch(cursor, /^\d+$|offset/);
  const [, url = ""] = /^<([^>]+)>;\s*rel="next"$/.exec(first.headers.get("Link") ?? "") ?? [];
  assert.deepEqual(Object.fromEntries(new URL(url).searchParams), { type: "order.shipped", limit: "4", cursor });
});

test("the last page has a null cursor and no link", async (t) => {
  const { page } = await start(t);
  const last = await page({ type: "order.shipped", limit: 100 });
  assert.equal(last.json.nextCursor, null);
  assert.equal(last.headers.get("Link"), null);
  assert.equal(last.json.data.length, seeded("order.shipped").length);
});

test("a page that ends exactly at the last event is the last", async (t) => {
  const { page } = await start(t);
  assert.equal((await page({ limit: 50 })).json.nextCursor, null);
});

test("a cursor only works with the filter it was issued for", async (t) => {
  const { get, page } = await start(t);
  const cursor = (await page({ type: "order.paid", limit: 2 })).json.nextCursor;
  problem(await get({ type: "order.shipped", cursor }), "invalid-cursor");
  problem(await get({ cursor }), "invalid-cursor");
  await page({ type: "order.paid", limit: 2, cursor });
});

test("a garbage or tampered cursor is a 400 problem", async (t) => {
  const { get } = await start(t);
  for (const cursor of ["%%%", "aGVsbG8", "12", "djF8eHx5fHo"]) {
    problem(await get({ cursor }), "invalid-cursor");
  }
});

test("the limit is between 1 and 100, with a default of 20", async (t) => {
  const { get, page } = await start(t);
  assert.equal((await page({})).json.data.length, 20);
  for (const limit of [0, 101]) {
    assert.equal(problem(await get({ limit }), "invalid-parameter").parameter, "limit");
  }
});
