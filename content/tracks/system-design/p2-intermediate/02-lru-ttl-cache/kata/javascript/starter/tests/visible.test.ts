import assert from "node:assert/strict";
import { test } from "node:test";
import { LruTtlCache } from "../lruTtlCache.ts";
import { FakeClock } from "./fakeClock.ts";

test("a value put can be read", () => {
  const cache = new LruTtlCache<string, string>(10, 300_000, new FakeClock().now);
  cache.put("user:1", "Ada");
  assert.equal(cache.get("user:1"), "Ada");
});

test("the least recently used entry is evicted", () => {
  const cache = new LruTtlCache<string, number>(2, 300_000, new FakeClock().now);
  cache.put("a", 1);
  cache.put("b", 2);
  cache.put("c", 3);
  assert.equal(cache.get("a"), undefined);
});
