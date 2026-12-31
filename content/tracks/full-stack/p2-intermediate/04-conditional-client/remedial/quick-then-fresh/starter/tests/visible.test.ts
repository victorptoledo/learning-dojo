import assert from "node:assert/strict";
import { test } from "node:test";
import { setImmediate as tick } from "node:timers/promises";
import { QueryCache } from "../cache.ts";

test("first nothing, then the data", async () => {
  const cache = new QueryCache(async (key) => key.toUpperCase(), 1000);
  assert.deepEqual(cache.get("songs"), { data: undefined, error: undefined, loading: true });
  await tick();
  assert.deepEqual(cache.get("songs"), { data: "SONGS", error: undefined, loading: false });
});
