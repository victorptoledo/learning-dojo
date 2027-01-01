import assert from "node:assert/strict";
import { test } from "node:test";
import { LruTtlCache } from "../lruTtlCache.ts";
import { FakeClock } from "./fakeClock.ts";

function setup(capacity: number) {
  const clock = new FakeClock();
  return { clock, cache: new LruTtlCache<string, number>(capacity, 60_000, clock.now) };
}

const stats = (hits: number, misses: number, evictions: number, expirations: number) => ({ hits, misses, evictions, expirations });

test("reads count hits and misses", () => {
  const { cache } = setup(10);
  cache.put("a", 1);
  cache.get("a");
  cache.get("a");
  cache.get("missing");
  assert.deepEqual(cache.stats(), stats(2, 1, 0, 0));
});

test("a read makes an entry recent", () => {
  const { cache } = setup(3);
  cache.put("a", 1);
  cache.put("b", 2);
  cache.put("c", 3);
  cache.get("a");
  cache.put("d", 4);
  assert.equal(cache.get("b"), undefined, "b was the least recently used");
  assert.equal(cache.get("a"), 1);
  assert.equal(cache.stats().evictions, 1);
});

test("overwriting a key refreshes it and evicts nothing", () => {
  const { cache } = setup(2);
  cache.put("a", 1);
  cache.put("b", 2);
  cache.put("a", 10);
  assert.equal(cache.stats().evictions, 0);
  cache.put("c", 3);
  assert.equal(cache.get("b"), undefined);
  assert.equal(cache.get("a"), 10);
  assert.equal(cache.size(), 2);
});

test("an entry expires exactly at its ttl", () => {
  const { cache, clock } = setup(10);
  cache.put("a", 1);
  clock.advance(59_999);
  assert.equal(cache.get("a"), 1);
  clock.advance(1);
  assert.equal(cache.get("a"), undefined);
  assert.deepEqual(cache.stats(), stats(1, 1, 0, 1));
});

test("entries can have their own ttl", () => {
  const { cache, clock } = setup(10);
  cache.put("short", 1, 5000);
  cache.put("long", 2);
  clock.advance(5000);
  assert.equal(cache.get("short"), undefined);
  assert.equal(cache.get("long"), 2);
  cache.put("long", 3, 1000);
  clock.advance(1000);
  assert.equal(cache.get("long"), undefined, "overwriting replaces the expiry too");
});

test("a full cache drops expired entries before live ones", () => {
  const { cache, clock } = setup(3);
  cache.put("old", 1, 1000);
  cache.put("b", 2);
  cache.put("c", 3);
  clock.advance(2000);
  cache.get("b");
  cache.get("c");
  cache.put("d", 4);
  assert.equal(cache.stats().evictions, 0, "the expired entry made room");
  assert.equal(cache.stats().expirations, 1);
  assert.equal(cache.size(), 3);
  assert.deepEqual(["b", "c", "d"].map((key) => cache.get(key)), [2, 3, 4]);
});

test("size counts only live entries", () => {
  const { cache, clock } = setup(10);
  cache.put("a", 1, 1000);
  cache.put("b", 2);
  assert.equal(cache.size(), 2);
  clock.advance(1000);
  assert.equal(cache.size(), 1);
  assert.equal(cache.stats().expirations, 1);
});

test("getOrLoad loads a missing key once and caches it", async () => {
  const { cache, clock } = setup(10);
  const asked: string[] = [];
  const loader = async (key: string) => asked.push(key) * 42;
  assert.equal(await cache.getOrLoad("answer", loader), 42);
  assert.equal(await cache.getOrLoad("answer", loader), 42);
  assert.deepEqual(asked, ["answer"], "the loader gets the key, once");
  assert.deepEqual(cache.stats(), stats(1, 1, 0, 0));
  clock.advance(60_000);
  assert.equal(await cache.getOrLoad("answer", async () => 7), 7, "an expired entry is loaded again");
});

test("concurrent misses on one key cause a single load", async () => {
  const { cache } = setup(10);
  let loads = 0;
  const loader = async () => {
    loads++;
    await new Promise((resolve) => setTimeout(resolve, 10));
    return 1;
  };
  const answers = await Promise.all(Array.from({ length: 16 }, () => cache.getOrLoad("hot", loader)));
  assert.deepEqual(answers, Array(16).fill(1));
  assert.equal(loads, 1, "the loader ran more than once for the same key");
  assert.deepEqual(cache.stats(), stats(15, 1, 0, 0));
});

test("a load that fails is not cached", async () => {
  const { cache } = setup(10);
  const failing = async (): Promise<number> => {
    throw new Error("database down");
  };
  await assert.rejects(cache.getOrLoad("k", failing), /database down/);
  assert.equal(cache.size(), 0);
  assert.equal(await cache.getOrLoad("k", async () => 5), 5, "the next caller tries again");
});

test("invalidate removes a key", () => {
  const { cache, clock } = setup(10);
  cache.put("a", 1);
  assert.equal(cache.invalidate("a"), true);
  assert.equal(cache.invalidate("a"), false);
  assert.equal(cache.get("a"), undefined);
  cache.put("b", 2, 1000);
  clock.advance(1000);
  assert.equal(cache.invalidate("b"), false, "an expired entry was not live");
});

test("impossible caches are refused", () => {
  const { now } = new FakeClock();
  assert.throws(() => new LruTtlCache(0, 1000, now), RangeError);
  assert.throws(() => new LruTtlCache(1, 0, now), RangeError);
  assert.throws(() => setup(1).cache.put("a", 1, -1), RangeError);
});
