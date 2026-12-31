import assert from "node:assert/strict";
import { test } from "node:test";
import { createCache } from "../cache.ts";

test("the second get does not call load", async () => {
  let calls = 0;
  const cache = createCache(async (key) => `${key} ${(calls += 1)}`, { ttlMs: 1000, maxEntries: 10 });
  assert.equal(await cache.get("eur"), "eur 1");
  assert.equal(await cache.get("eur"), "eur 1");
  assert.equal(calls, 1);
});
