import assert from "node:assert/strict";
import { test } from "node:test";
import { createApi } from "../api.ts";
import { EventStore } from "../events.ts";
import { serve } from "./client.ts";

test("the first page has twenty events and a next cursor", async (t) => {
  const send = await serve(t, createApi(new EventStore()));
  const { status, json } = await send("GET", "/events");
  assert.equal(status, 200);
  assert.equal(json.data.length, 20);
  assert.equal(typeof json.nextCursor, "string");
});

test("a garbage cursor is a 400", async (t) => {
  const send = await serve(t, createApi(new EventStore()));
  assert.equal((await send("GET", "/events?cursor=not+a+cursor")).status, 400);
});
